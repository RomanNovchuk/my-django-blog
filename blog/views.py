import json
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from .models import Post, Author, Comment
from .forms import PostForm,CommentForm
from django.contrib.auth.decorators import login_required
from django.utils.text import slugify
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Prefetch, Q
import requests
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from decouple import config
from openai import OpenAI
from rest_framework import viewsets
from .serializers import PostSerializer






def post_list(request):
    posts = Post.objects.filter(published=True).order_by('-created_at')
    return render(request, 'blog/post_list.html', {'posts': posts})

@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)

            try:
                author = Author.objects.get(user=request.user)
            except Author.DoesNotExist:
                author = Author.objects.create(user=request.user)

            post.author = author

            if not post.slug:
                post.slug = slugify(post.title)

            post.save()
            return redirect('post_list')
    else:
        form = PostForm()

    return render(request, 'blog/create_post.html', {'form': form})


@login_required
def edit_post(request, slug):
    post = get_object_or_404(Post, slug=slug)

    if post.author.user != request.user:
        return HttpResponseForbidden("У вас немає прав редагувати цей пост.")

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_list')
    else:
        form = PostForm(instance=post)

    return render(request, 'blog/edit_post.html', {'form': form, 'post': post})


@login_required
def delete_post(request, slug):
    post = get_object_or_404(Post, slug=slug)

    if post.author.user != request.user:
        return HttpResponseForbidden("У вас немає прав видаляти цей пост.")

    if request.method == 'POST':
        post.delete()
        return redirect('post_list')

    return render(request, 'blog/delete_post.html', {'post': post})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)
    root_comments_qs = Comment.objects.filter(post=post, parent=None).order_by('created_at')
    replies_qs = Comment.objects.filter(post=post, is_deleted=False, parent__isnull=False)
    comments = root_comments_qs.prefetch_related('replies')

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = CommentForm(request.POST)
            if form.is_valid():
                parent_id = request.POST.get('parent_id')
                parent_comment = Comment.objects.get(id=parent_id) if parent_id else None

                comment = form.save(commit=False)
                comment.user = request.user
                comment.post = post
                comment.parent = parent_comment
                comment.save()
                return redirect('post_detail', slug=slug)
        else:
            return redirect('login')
    else:
        form = CommentForm()

    return render(request, 'blog/post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form,
    })

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer



@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    if comment.user != request.user:
        return HttpResponseForbidden("У вас немає прав на видалення цього коментаря.")

    if request.method == 'POST':
        slug = comment.post.slug
        comment.is_deleted = True
        comment.save()
        return redirect('post_detail', slug=slug)

    return render(request, 'blog/delete_comment.html', {'comment': comment})


@login_required
@require_POST
def ajax_delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    if comment.user != request.user:
        return JsonResponse({'error': 'Немає прав на видалення.'}, status=403)

    comment.is_deleted = True
    comment.save()
    return JsonResponse({'success': True, 'comment_id': comment_id})



@login_required
@csrf_exempt
def generate_comment(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        post_title = data.get('post_title')

        prompt = f"Напиши короткий доброзичливий коментар до блогу з назвою: {post_title}"

        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}"
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 60,
            "temperature": 0.7
        }

        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()

            comment_text = result['choices'][0]['message']['content']
            return JsonResponse({'comment': comment_text})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Метод не підтримується'}, status=405)
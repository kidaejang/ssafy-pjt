from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Category, Book, Thread, Comment
from .serializers import (
    CategorySerializer, BookListSerializer, BookDetailSerializer,
    ThreadListSerializer, ThreadSerializer, CommentSerializer,
)


@api_view(['GET'])
def category_list(request):
    categories = Category.objects.all()
    return Response(CategorySerializer(categories, many=True).data)


@api_view(['GET'])
def book_list(request):
    books = Book.objects.all()
    return Response(BookListSerializer(books, many=True).data)


@api_view(['GET'])
def book_detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    return Response(BookDetailSerializer(book).data)


@api_view(['GET'])
def thread_list(request):
    threads = Thread.objects.select_related('book')
    return Response(ThreadListSerializer(threads, many=True).data)


@api_view(['GET', 'PUT', 'DELETE'])
def thread_detail(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    if request.method == 'GET':
        return Response(ThreadSerializer(thread).data)
    if request.method == 'PUT':
        serializer = ThreadSerializer(thread, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    thread.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
def create_thread(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = ThreadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(book=book)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def create_comment(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    serializer = CommentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(thread=thread)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def comment_detail(request, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk)
    if request.method == 'GET':
        return Response(CommentSerializer(comment).data)
    if request.method == 'PUT':
        serializer = CommentSerializer(comment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    comment.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

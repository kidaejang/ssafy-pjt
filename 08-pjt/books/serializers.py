from rest_framework import serializers
from .models import Category, Book, Thread, Comment


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name')


class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'cover')


class BookThreadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Thread
        fields = ('id', 'title', 'content', 'reading_date')


class BookDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    thread_set = BookThreadSerializer(source='threads', many=True, read_only=True)
    thread_count = serializers.IntegerField(source='threads.count', read_only=True)

    class Meta:
        model = Book
        fields = '__all__'


class ThreadListSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = Thread
        fields = ('id', 'title', 'book_title')


class ThreadCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ('id', 'content', 'created_at', 'updated_at')


class ThreadSerializer(serializers.ModelSerializer):
    # 게시글 생성/수정/상세 조회 공용
    book = BookListSerializer(read_only=True)
    comment_set = ThreadCommentSerializer(source='comments', many=True, read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)

    class Meta:
        model = Thread
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class CommentSerializer(serializers.ModelSerializer):
    thread_title = serializers.CharField(source='thread.title', read_only=True)

    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ('thread', 'created_at', 'updated_at')

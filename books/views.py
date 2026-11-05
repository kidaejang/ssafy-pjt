from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from .models import Book, Thread
from .forms import BookForm, ThreadForm


# Create your views here.
@require_GET
def index(request):
    books = Book.objects.all()
    context = {
        'books': books
    }
    return render(request, 'books/index.html', context)

@login_required
@require_http_methods(["GET", "POST"])
def create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)

        if form.is_valid():
            book = form.save(commit=False)
            book.user = request.user
            book.save()
            return redirect('books:detail', book.pk)
            # 책 생성 후 생성한 책 상세보기로 넘어감
    else: # request.method == 'GET'
        form = BookForm()

    context = {
        'form': form,
    }
    return render(request, 'books/create.html', context)

@require_GET
def detail(request, book_pk):
    book = Book.objects.get(pk=book_pk)
    threads = book.threads.all()

    context = {
        'book' : book,
        'threads' : threads,
    }   

    return render(request, 'books/detail.html', context)

@login_required
@require_http_methods(['GET', 'POST'])
def update(request, book_pk):
    book = Book.objects.get(pk=book_pk)

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books:detail', book.pk)
    else:
        form = BookForm(instance=book)
    context = {
        'book': book,
        'form': form,
    }
    return render(request, 'books/update.html', context)

@login_required
@require_POST
def delete(request, book_pk):
    book = Book.objects.get(pk=book_pk)

    if book.user != request.user:
        return redirect('books:index', book.pk)
    book.delete()
    return redirect('books:index')

# Thread CRUD =====================
@login_required
@require_http_methods(["GET", "POST"])
def thread_create(request, book_pk):
    book = Book.objects.get(pk=book_pk)

    if request.method == 'POST':
        form = ThreadForm(request.POST)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.book = book
            thread.user = request.user
            thread.save()
            return redirect('books:thread_detail', thread.pk)
    else:
        form = ThreadForm()

    context = {
        'book': book,
        'form' : form,
    }
    return render(request, 'books/thread_create.html', context)

def thread_detail(request, thread_pk):
    thread = Thread.objects.get(pk=thread_pk)
    context = {
        'thread': thread
    }
    return render(request, 'books/thread_detail.html', context)

@login_required
@require_http_methods(["GET", "POST"])
def thread_update(request, thread_pk):
    thread = Thread.objects.get(pk=thread_pk)

    if request.method == "POST":
        form = ThreadForm(request.POST, instance=thread)
        if form.is_valid():
            form.save()
            return redirect('books:thread_detail', thread_pk)
    else:
        form = ThreadForm(instance=thread)

    context = {
        'thread': thread,
        'form' : form,
    }
    return render(request, 'books/thread_update.html', context)

@login_required
@require_POST
def thread_delete(request, thread_pk):
    thread = Thread.objects.get(pk=thread_pk)
    book_pk = thread.book.pk
    thread.delete()
    return redirect('books:detail', book_pk)


@login_required
@require_POST
def like(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)

    if thread.like_users.filter(pk=request.user.pk).exists():
        thread.like_users.remove(request.user)
    else:
        thread.like_users.add(request.user)

    return redirect('books:thread_detail', thread_pk=thread.pk)
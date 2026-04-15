from django.shortcuts import render, redirect
from django.db.models import Sum
from django.http import JsonResponse
from .models import *

# --- HELPER FUNCTION ---
def get_ordered_posts():
    """Returns a list of unique posts in the order they were added to the DB."""
    posts = []
    for c in Candidates.objects.all():
        if c.Post and c.Post not in posts:
            posts.append(c.Post)
    return posts

# --- VIEWS ---
def calculate(request):
    return render(request, 'calculate.html')

def maketable(request):
    # (Keeping your original maketable logic exactly the same)
    if request.POST:
        num_classes = int(request.POST.get('num_classes'))   
        num_rows = int(request.POST.get('num_rows'))
        num_columns = int(request.POST.get('num_columns'))
        pupils = list(range(250))
        classes = list(range(num_classes))
        columns = list(range(num_columns))
        rows = list(range(num_rows))
        door, window = len(columns)/2, len(columns)/2
        context = {
            'classes': classes, 'rows': rows, 'columns': columns,
            'door': door, 'window': window, 'students': pupils
        }
        return render(request, 'table.html', context)
    return render(request, 'table.html')

def recordvote(request, id):
    if request.method == 'POST':
        candidate = Candidates.objects.get(id=id)
        VoteState.objects.update_or_create(id=1, defaults={'current_candidate': candidate})
        
        # Safely increment votes
        candidate.Votes = (candidate.Votes or 0) + 1
        candidate.save()
        
        # Advance the machine to the next post
        state, _ = displaystate.objects.get_or_create(id=1, defaults={'current_post_index': 0})
        state.current_post_index += 1 
        state.save()
        
    return redirect('display')

def display_view(request):
    state, _ = displaystate.objects.get_or_create(id=1, defaults={'current_post_index': -1})
    posts = get_ordered_posts()
    
    # If the machine is locked (-1) or voting is finished (index >= total posts)
    if state.current_post_index == -1 or state.current_post_index >= len(posts):
        return render(request, 'vote_recorded.html') # The success/locked screen
    
    # Otherwise, show the candidates for the current post
    current_post = posts[state.current_post_index]
    candidates = Candidates.objects.filter(Post=current_post)
    
    context = {
        'candidates': candidates,
        'current_post_name': current_post,
        'current_index': state.current_post_index,
    }
    return render(request, 'voting_screen.html', context)

def control_view(request):
    state, _ = displaystate.objects.get_or_create(id=1, defaults={'current_post_index': -1})
    candidates = Candidates.objects.all()
    total_votes = candidates.aggregate(Sum('Votes'))['Votes__sum'] or 0
    posts = get_ordered_posts()

    # Handle Candidate Creation
    if 'create' in request.POST:
        candidate = request.POST.get('candidate')
        post = request.POST.get('post')
        symbol = request.FILES.get('symbol')
        Candidates.objects.create(Candidate=candidate, Post=post, Symbol=symbol, Votes=0)
        return redirect('control')

    # Handle Presiding Officer Machine Controls
    if "start_voting" in request.POST:
        state.current_post_index = 0 # Unlock machine for next voter
        state.save()
        return redirect('control')
        
    if "lock_machine" in request.POST:
        state.current_post_index = -1 # Lock machine / Show Success screen
        state.save()
        return redirect('control')

    # Determine what is currently on the screen
    if state.current_post_index == -1:
        status_text = "LOCKED / SUCCESS SCREEN"
    elif state.current_post_index >= len(posts):
        status_text = "VOTING FINISHED"
    else:
        status_text = f"VOTING FOR: {posts[state.current_post_index]}"

    context = {
        'candidates': candidates,
        'total_votes': total_votes,
        'status_text': status_text,
    }
    return render(request, 'precide.html', context)

def get_vvpat(request):
    state = VoteState.objects.first()
    display_state, _ = displaystate.objects.get_or_create(id=1, defaults={'current_post_index': -1})
    
    # Clear the VVPAT display if a new voter has just started
    if display_state.current_post_index == 0:
        VoteState.objects.all().delete()
        return JsonResponse({'name': ''})
        
    if state and state.current_candidate:
        return JsonResponse({'name': state.current_candidate.Candidate})
        
    return JsonResponse({'name': ''})

def vvpat_display(request):
    return render(request, 'vvpat_display.html') 

def deletecandidate(request, id):
    candidate = Candidates.objects.get(id=id)
    candidate.delete()
    return redirect('control')

def editcandidate(request, id):
    candidate = Candidates.objects.get(id=id)
    
    if request.method == 'POST':
        candidate.Candidate = request.POST.get('candidate')
        candidate.Post = request.POST.get('post')
        candidate.Votes = request.POST.get('votes')
        
        # NEW: Check if a new file was uploaded
        new_symbol = request.FILES.get('symbol')
        if new_symbol:
            candidate.Symbol = new_symbol # Overwrite the old image with the new one
            
        candidate.save()
        return redirect('control')
        
    return render(request, 'edit.html', {'candidate': candidate})


# Add this at the bottom of your views.py
def check_machine_status(request):
    state, _ = displaystate.objects.get_or_create(id=1, defaults={'current_post_index': -1})
    posts = get_ordered_posts()
    
    # Figure out the exact text based on the index
    if state.current_post_index == -1:
        status_text = "LOCKED / SUCCESS SCREEN"
    elif state.current_post_index >= len(posts):
        status_text = "VOTING FINISHED"
    else:
        status_text = f"VOTING FOR: {posts[state.current_post_index]}"

    # Send BOTH the number and the text back to the browser
    return JsonResponse({
        'current_index': state.current_post_index,
        'status_text': status_text
    })
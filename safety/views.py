from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Incident
from .utils import calculate_danger_score, get_ai_response, haversine
import json
from datetime import datetime

def index(request):
    """
    Main map view.
    """
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'safety/index.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'safety/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('index')
    else:
        form = AuthenticationForm()
    return render(request, 'safety/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def get_incidents(request):
    """
    Fetch incidents within 2-5 km radius.
    """
    try:
        lat = float(request.GET.get('lat'))
        lng = float(request.GET.get('lng'))
        radius = float(request.GET.get('radius', 5)) # Default to 5km
        
        all_incidents = Incident.objects.all()
        nearby_incidents = []
        
        for incident in all_incidents:
            dist = haversine(lng, lat, incident.longitude, incident.latitude)
            if dist <= radius:
                nearby_incidents.append({
                    'id': incident.id,
                    'lat': incident.latitude,
                    'lng': incident.longitude,
                    'type': incident.incident_type,
                    'time': incident.time,
                    'description': incident.description,
                    'created_at': incident.created_at.isoformat()
                })
        
        # Sort by created_at descending
        nearby_incidents.sort(key=lambda x: x['created_at'], reverse=True)
        
        # Calculate danger score for this location
        incidents_objs = [Incident.objects.get(id=inc['id']) for inc in nearby_incidents]
        score, label = calculate_danger_score(lat, lng, incidents_objs)
        
        # Get AI response
        ai_msg = get_ai_response(lat, lng, incidents_objs, score, label)
        
        return JsonResponse({
            'incidents': nearby_incidents[:5], # Return only top 5 for info panel
            'all_nearby_count': len(nearby_incidents),
            'danger_score': score,
            'safety_label': label,
            'ai_message': ai_msg
        })
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid coordinates or radius'}, status=400)

@csrf_exempt
@login_required
def report_incident(request):
    """
    Save a new incident reported by the user.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            incident = Incident.objects.create(
                latitude=float(data['lat']),
                longitude=float(data['lng']),
                incident_type=data['type'],
                time=data['time'],
                description=data.get('description', '')
            )
            return JsonResponse({
                'status': 'success',
                'id': incident.id,
                'message': '🚨 Incident reported successfully!'
            })
        except (KeyError, ValueError, json.JSONDecodeError):
            return JsonResponse({'error': 'Invalid data provided'}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
def get_heatmap_data(request):
    """
    Get all incidents for the heatmap.
    """
    incidents = Incident.objects.all()
    data = [[inc.latitude, inc.longitude, 1] for inc in incidents] # Lat, Lng, Intensity
    return JsonResponse({'heatmap_data': data})

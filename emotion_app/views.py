from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.files.base import ContentFile
from django.db.models import Count, Avg
from .models import AudioUpload
import os
import base64
import random
import json
from datetime import datetime, timedelta
from collections import Counter

def home(request):
    return render(request, 'emotion_app/home.html')

def upload_audio(request):
    if request.method == 'POST':
        # Handle regular file upload
        if request.FILES.get('audio_file'):
            audio_file = request.FILES['audio_file']
            
            # Validate file type
            allowed_extensions = ['.wav', '.mp3', '.m4a', '.flac']
            file_extension = os.path.splitext(audio_file.name)[1].lower()
            
            if file_extension not in allowed_extensions:
                messages.error(request, 'Please upload a valid audio file (.wav, .mp3, .m4a, .flac)')
                return redirect('emotion_app:home')
            
            # Validate file size (10MB limit)
            if audio_file.size > 10 * 1024 * 1024:
                messages.error(request, 'File size must be less than 10MB')
                return redirect('emotion_app:home')
            
            # Save the upload
            upload = AudioUpload.objects.create(audio_file=audio_file)
            
        # Handle recorded audio
        elif request.POST.get('recorded_audio'):
            try:
                # Decode base64 audio data
                audio_data = request.POST.get('recorded_audio')
                format_info, audio_base64 = audio_data.split(',', 1)
                audio_binary = base64.b64decode(audio_base64)
                
                # Create a file name
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'recording_{timestamp}.wav'
                
                # Create ContentFile and save
                audio_file = ContentFile(audio_binary, name=filename)
                upload = AudioUpload.objects.create(audio_file=audio_file)
                
            except Exception as e:
                messages.error(request, 'Error processing recorded audio. Please try again.')
                return redirect('emotion_app:home')
        
        else:
            messages.error(request, 'Please select an audio file or record audio')
            return redirect('emotion_app:home')
        
        # Simulate emotion prediction (replace with actual ML model)
        emotions = ['happy', 'sad', 'angry', 'fear', 'neutral', 'surprise']
        predicted_emotion = random.choice(emotions)
        confidence_score = round(random.uniform(75.0, 95.0), 1)
        
        # Generate emotion probabilities for charts
        emotion_probabilities = {}
        remaining_probability = 100 - confidence_score
        
        for emotion in emotions:
            if emotion == predicted_emotion:
                emotion_probabilities[emotion] = confidence_score
            else:
                # Distribute remaining probability among other emotions
                prob = round(random.uniform(1, remaining_probability/3), 1)
                emotion_probabilities[emotion] = prob
                remaining_probability -= prob
        
        # Store probabilities as JSON in a new field (you might want to add this field to model)
        upload.predicted_emotion = predicted_emotion
        upload.confidence_score = confidence_score
        upload.save()
        
        messages.success(request, f'Audio analyzed successfully! Detected emotion: {predicted_emotion.title()}')
        return redirect('emotion_app:result', result_id=upload.id)
    
    return redirect('emotion_app:home')

def result(request, result_id):
    upload = get_object_or_404(AudioUpload, id=result_id)
    return render(request, 'emotion_app/result.html', {'upload': upload})

def dashboard(request):
    # Get all uploads
    uploads = AudioUpload.objects.all().order_by('-uploaded_at')
    
    # Calculate statistics
    total_analyses = uploads.count()
    recent_uploads = uploads[:10]
    
    if total_analyses > 0:
        # Most common emotion
        emotion_counts = uploads.values('predicted_emotion').annotate(
            count=Count('predicted_emotion')
        ).order_by('-count')
        
        most_common_emotion = emotion_counts[0]['predicted_emotion'] if emotion_counts else 'neutral'
        
        # Average confidence
        avg_confidence = round(uploads.aggregate(Avg('confidence_score'))['confidence_score__avg'] or 0, 1)
        
        # Today's analyses
        today = datetime.now().date()
        analyses_today = uploads.filter(uploaded_at__date=today).count()
        
        # Prepare data for charts
        emotion_counts_list = [(item['predicted_emotion'], item['count']) for item in emotion_counts]
        
        # Weekly data (mock data for demo)
        weekly_data = [random.randint(0, 10) for _ in range(7)]
        
        # Confidence distribution (mock data)
        confidence_data = [2, 5, 8, 12]  # 60-70%, 70-80%, 80-90%, 90-100%
        
    else:
        most_common_emotion = 'neutral'
        avg_confidence = 0
        analyses_today = 0
        emotion_counts_list = []
        weekly_data = [0] * 7
        confidence_data = [0] * 4
    
    context = {
        'total_analyses': total_analyses,
        'most_common_emotion': most_common_emotion,
        'avg_confidence': avg_confidence,
        'analyses_today': analyses_today,
        'recent_uploads': recent_uploads,
        'emotion_counts': emotion_counts_list,
        'weekly_data': json.dumps(weekly_data),
        'confidence_data': json.dumps(confidence_data),
    }
    
    return render(request, 'emotion_app/dashboard.html', context)
from django.db import models

class AudioUpload(models.Model):
    audio_file = models.FileField(upload_to='uploads/')
    predicted_emotion = models.CharField(max_length=50, blank=True)
    confidence_score = models.FloatField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Audio {self.id} - {self.predicted_emotion}"
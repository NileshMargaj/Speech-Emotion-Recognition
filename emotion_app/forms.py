from django import forms
from .models import AudioUpload

class AudioUploadForm(forms.ModelForm):
    class Meta:
        model = AudioUpload
        fields = ['audio_file']
        widgets = {
            'audio_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.wav,.mp3,.m4a,.flac'
            })
        }
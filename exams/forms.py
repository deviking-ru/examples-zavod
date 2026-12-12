from django import forms

class ImportExamsForm(forms.Form):
    file = forms.FileField(label="Выберите Excel-файл")
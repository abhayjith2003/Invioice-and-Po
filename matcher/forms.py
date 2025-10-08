from django import forms

class UploadPDFForm(forms.Form):
    invoice = forms.FileField(label="Invoice PDF", required=True)
    po = forms.FileField(label="Purchase Order PDF", required=True)

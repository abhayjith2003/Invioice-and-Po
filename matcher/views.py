from django.shortcuts import render
from django.conf import settings
import os
from PyPDF2 import PdfReader
import difflib

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file."""
    text = ""
    with open(pdf_path, 'rb') as f:
        reader = PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text.strip()

def compare(request):
    context = {"status": "Not compared"}

    if request.method == 'POST':
        invoice_file = request.FILES.get('invoice_file')
        po_file = request.FILES.get('po_file')

        if not invoice_file or not po_file:
            context['status'] = "Error: Both invoice and PO files are required."
            return render(request, 'matcher/upload.html', context)

        # Save uploaded files
        invoice_path = os.path.join(settings.MEDIA_ROOT, invoice_file.name)
        po_path = os.path.join(settings.MEDIA_ROOT, po_file.name)

        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

        with open(invoice_path, 'wb+') as f:
            for chunk in invoice_file.chunks():
                f.write(chunk)

        with open(po_path, 'wb+') as f:
            for chunk in po_file.chunks():
                f.write(chunk)

        # Extract text
        invoice_text = extract_text_from_pdf(invoice_path)
        po_text = extract_text_from_pdf(po_path)

        # Compare text similarity
        ratio = difflib.SequenceMatcher(None, invoice_text, po_text).ratio()
        match_percent = round(ratio * 100, 2)

        if match_percent > 85:
            status = f"✅ Match ({match_percent}% similar)"
        else:
            status = f"❌ Mismatch ({match_percent}% similar)"

        context.update({
            "invoice_file": invoice_file.name,
            "po_file": po_file.name,
            "invoice_data": invoice_text[:1500] or "No text extracted.",
            "po_data": po_text[:1500] or "No text extracted.",
            "status": status,
        })

    return render(request, 'matcher/upload.html', context)

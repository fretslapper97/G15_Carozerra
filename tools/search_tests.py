#!/usr/bin/env python
import pypdf

pdf_path = r'C:\Users\Mew\carozerra\for LLM\Dolphins Logo on Logitech G15 from gemini.pdf'
with open(pdf_path, 'rb') as f:
    pdf_reader = pypdf.PdfReader(f)
    total_pages = len(pdf_reader.pages)
    
    # Focus on pages around the testing phase
    for i in range(140, min(160, total_pages)):
        text = pdf_reader.pages[i].extract_text() or ""
        if any(word in text.lower() for word in ['stripe', 'test', 'wrote', 'blank', 'working', 'verify']):
            print(f'\n{"="*70}\nPAGE {i+1}\n{"="*70}')
            print(text)

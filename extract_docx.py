from docx import Document

try:
    doc = Document(r"d:\Development\Hackathon\FreelanceFlow_PK_PRD.docx")

    # Extract all paragraphs
    paragraphs = []
    for para in doc.paragraphs:
        paragraphs.append(para.text)

    # Write to file
    output_path = r"d:\Development\Hackathon\extracted_content.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        for para in paragraphs:
            f.write(para + "\n")

    print(f"SUCCESS: Extracted {len(paragraphs)} paragraphs to {output_path}")

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()

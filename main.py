import PyPDF2
import pyttsx3
import os

def pdf_to_audio(pdf_path, output_filename="audiobook.mp3"):
    # 1. Check if file exists
    if not os.path.exists(pdf_path):
        print(f"Error: The file '{pdf_path}' was not found.")
        return

    # 2. Initialize the speaker
    speaker = pyttsx3.init()

    # Optional: Change voice speed (rate)
    rate = speaker.getProperty('rate')
    speaker.setProperty('rate', 150) # Slower is often clearer

    try:
        # 3. Open the PDF file
        with open(pdf_path, 'rb') as book:
            pdf_reader = PyPDF2.PdfReader(book)
            pages = len(pdf_reader.pages)
            print(f"Found {pages} pages in '{pdf_path}'. Starting conversion...")

            full_text = ""

            # 4. Extract text from each page
            for page_num in range(pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                if text:
                    full_text += text
                print(f"Processed page {page_num + 1}/{pages}")

            # 5. Save to audio file
            print("Saving audio file... this might take a moment.")
            speaker.save_to_file(full_text, output_filename)
            speaker.runAndWait()

            print(f"Success! Audiobook saved as '{output_filename}'")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # You can change 'book.pdf' to the name of any PDF in your folder
    pdf_to_audio("book.pdf")
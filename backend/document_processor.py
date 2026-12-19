from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument

from langchain_core.documents import Document


def load_document(file_path):

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    documents = []

    if extension == ".txt":

        text = file_path.read_text(
            encoding="utf-8"
        )

        documents.append(
            Document(
                page_content=text,
                metadata={
                    "source": file_path.name,
                    "page": 1
                }
            )
        )

    elif extension == ".pdf":

        reader = PdfReader(str(file_path))

        for page_number, page in enumerate(
            reader.pages, start=1
        ):

            text = page.extract_text() or ""

            if text.strip():

                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": file_path.name,
                            "page": page_number
                        }
                    )
                )

    elif extension == ".docx":

        doc = DocxDocument(str(file_path))

        text = "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
            if paragraph.text.strip()
        )

        if text.strip():

            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": file_path.name
                    }
                )
            )

    else:
        raise ValueError("Unsupported file format")

    return documents


def load_knowledge_base(folder):

    all_documents = []

    folder = Path(folder)

    for file_path in folder.iterdir():

        if file_path.is_file():

            try:

                docs = load_document(file_path)

                all_documents.extend(docs)

            except Exception as error:

                print(
                    f"Could not load {file_path.name}: {error}"
                )

    return all_documents
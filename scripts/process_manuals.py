"""
Script to pre-process existing PDF manuals in the Manuals/ directory
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.pdf_processor import PDFProcessor
from backend.services.rag_service import RAGService

async def process_manuals():
    """Process all PDFs in the Manuals directory"""
    manuals_dir = Path(__file__).parent.parent / "Manuals"
    
    if not manuals_dir.exists():
        print(f"Manuals directory not found: {manuals_dir}")
        return
    
    pdf_files = list(manuals_dir.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {manuals_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s) to process")
    
    # Initialize services
    pdf_processor = PDFProcessor()
    rag_service = RAGService()
    await rag_service.initialize()
    
    # Process each PDF
    for pdf_file in pdf_files:
        print(f"\nProcessing: {pdf_file.name}")
        try:
            chunks = await pdf_processor.process_pdf(str(pdf_file))
            await rag_service.add_documents(chunks, pdf_file.name)
            print(f"✓ Successfully processed {pdf_file.name} ({len(chunks)} chunks)")
        except Exception as e:
            print(f"✗ Error processing {pdf_file.name}: {str(e)}")
    
    print("\n✓ All manuals processed successfully!")

if __name__ == "__main__":
    asyncio.run(process_manuals())


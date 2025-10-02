from mcp.server.fastmcp import FastMCP
from pydantic import Field
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string.",
)
def read_document(
    doc_id: str = Field(description="The ID of the document to read.")
) -> str:
    print(f"Reading document with ID: {doc_id}")
    if doc_id not in docs:
        raise ValueError(f"Document with ID {doc_id} not found.")
    return docs[doc_id]

@mcp.tool(
    name="edit_document",
    description="Edit the contents of a document",
)
def edit_document(
    doc_id: str = Field(description="The ID of the document to edit."),
    old_str: str = Field(description="The text to replace. Must match exactly including whitespace."),
    new_str: str = Field(description="The new text to enter in the place of the old text.")
) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID {doc_id} not found.")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)

# TODO: Write a resource to return all doc id's

@mcp.resource(
        "docs://documents",
        mime_type="application/json",
        description="List all document IDs available in the system.",
)
def list_documents() -> list[str]:
    return list(docs.keys())

@mcp.resource(
        "docs://documents/{doc_id}",
        mime_type="text/plain",
        description="Get the contents of a specific document by its ID.",
)
def get_document(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID {doc_id} not found.")
    return docs[doc_id]

# TODO: Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Format the contents of a document.",
)
def format_document(doc_id: str = Field(description="The ID of the document to format.")) -> list[base.Message]:
    if doc_id not in docs:
        raise ValueError(f"Document with ID {doc_id} not found.")
    prompt = f"""
    Your goal is to reformat a document to be written in markdown syntax.

    The id of the document you need to reformat is:
    <document_id>
        {doc_id}
    </document_id>
    Add in headers, bullet points etc as necessary. Feel free to add in existing.
    Use the 'edit_document' tool to edit the document. After you have reformatted the document, use the 'read_doc_contents' tool to read the contents of the document and ensure it is in markdown format.
    
    """
    return [
        base.UserMessage(prompt),
    ]

# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")


import { useEffect, useRef, useState } from "react";
import {
  FileText,
  Upload,
  Trash2,
  Loader2,
  Eye,
  X,
  RefreshCw
} from "lucide-react";

import {
  apiRequest,
  type UploadedDocument,
  type DocumentDetail
} from "../services/api";

export default function Documents() {
  const [documents, setDocuments] = useState<UploadedDocument[]>([]);
  const [selectedDocument, setSelectedDocument] =
    useState<DocumentDetail | null>(null);

  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const fileInputRef = useRef<HTMLInputElement>(null);

  async function loadDocuments() {
    try {
      setError("");

      const data = await apiRequest<UploadedDocument[]>(
        "/api/documents"
      );

      setDocuments(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not load documents."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadDocuments();
  }, []);

  async function handleUpload(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0];

    if (!file) return;

    setError("");
    setSuccess("");

    const allowedExtensions = [".pdf", ".txt", ".docx"];

    const extension = file.name
      .substring(file.name.lastIndexOf("."))
      .toLowerCase();

    if (!allowedExtensions.includes(extension)) {
      setError("Only PDF, TXT and DOCX files are supported.");
      event.target.value = "";
      return;
    }

    if (file.size === 0) {
      setError("The selected file is empty.");
      event.target.value = "";
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("File size cannot exceed 10 MB.");
      event.target.value = "";
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      setUploading(true);

      await apiRequest<UploadedDocument>("/api/documents", {
        method: "POST",
        body: formData
      });

      setSuccess("Document uploaded successfully!");

      await loadDocuments();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Document upload failed."
      );
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  async function openDocument(id: number) {
    setError("");

    try {
      const data = await apiRequest<DocumentDetail>(
        `/api/documents/${id}`
      );

      setSelectedDocument(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not open document."
      );
    }
  }

  async function deleteDocument(id: number) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this document?"
    );

    if (!confirmed) return;

    setError("");
    setSuccess("");

    try {
      await apiRequest(`/api/documents/${id}`, {
        method: "DELETE"
      });

      setDocuments((previous) =>
        previous.filter((document) => document.id !== id)
      );

      if (selectedDocument?.id === id) {
        setSelectedDocument(null);
      }

      setSuccess("Document deleted successfully!");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not delete document."
      );
    }
  }

  function formatFileSize(bytes: number): string {
    if (bytes < 1024) {
      return `${bytes} B`;
    }

    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  return (
    <div className="max-w-6xl mx-auto space-y-8">

      <div>
        <p className="text-sm font-semibold text-primary">
          KNOWLEDGE LIBRARY
        </p>

        <h1 className="text-3xl font-bold text-gray-900 mt-2">
          My Documents
        </h1>

        <p className="text-gray-500 mt-2">
          Upload and manage documents for your AI research.
        </p>
      </div>

      <div className="bg-white rounded-2xl border border-gray-200 p-8">
        <div className="flex flex-col items-center text-center">

          <div className="w-16 h-16 rounded-2xl bg-indigo-50 flex items-center justify-center">
            <Upload size={30} className="text-primary" />
          </div>

          <h2 className="text-xl font-semibold mt-4">
            Upload a research document
          </h2>

          <p className="text-sm text-gray-500 mt-2">
            PDF, TXT and DOCX files supported. Maximum size: 10 MB.
          </p>

          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,.docx"
            onChange={handleUpload}
            className="hidden"
          />

          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="mt-6 px-6 py-3 bg-primary text-white rounded-xl font-semibold hover:opacity-90 disabled:opacity-60 flex items-center gap-2"
          >
            {uploading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Uploading...
              </>
            ) : (
              <>
                <Upload size={18} />
                Choose Document
              </>
            )}
          </button>

        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 p-4 rounded-xl">
          {error}
        </div>
      )}

      {success && (
        <div className="bg-green-50 border border-green-200 text-green-700 p-4 rounded-xl">
          {success}
        </div>
      )}

      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-900">
            Uploaded Documents
          </h2>

          <button
            onClick={() => void loadDocuments()}
            className="text-sm text-primary flex items-center gap-2 hover:underline"
          >
            <RefreshCw size={15} />
            Refresh
          </button>
        </div>

        {loading ? (
          <div className="text-center py-12 text-gray-500">
            Loading documents...
          </div>
        ) : documents.length === 0 ? (
          <div className="bg-white border border-gray-200 rounded-2xl p-12 text-center">
            <FileText
              size={40}
              className="mx-auto text-gray-300"
            />

            <h3 className="font-semibold text-gray-700 mt-4">
              No documents uploaded yet
            </h3>

            <p className="text-sm text-gray-500 mt-2">
              Upload your first research document to get started.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

            {documents.map((document) => (
              <div
                key={document.id}
                className="bg-white border border-gray-200 rounded-2xl p-5 flex items-center gap-4"
              >
                <div className="w-12 h-12 shrink-0 rounded-xl bg-indigo-50 flex items-center justify-center">
                  <FileText
                    className="text-primary"
                    size={24}
                  />
                </div>

                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-gray-800 truncate">
                    {document.original_filename}
                  </h3>

                  <p className="text-xs text-gray-500 mt-1">
                    {document.file_type.toUpperCase()} ·{" "}
                    {formatFileSize(document.file_size)}
                  </p>

                  <p className="text-xs text-gray-400 mt-1">
                    {new Date(
                      document.created_at
                    ).toLocaleDateString()}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => void openDocument(document.id)}
                    title="View extracted text"
                    className="p-2 rounded-lg text-indigo-600 hover:bg-indigo-50"
                  >
                    <Eye size={18} />
                  </button>

                  <button
                    onClick={() => void deleteDocument(document.id)}
                    title="Delete document"
                    className="p-2 rounded-lg text-red-500 hover:bg-red-50"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
            ))}

          </div>
        )}
      </div>

      {selectedDocument && (
        <div className="bg-white border border-gray-200 rounded-2xl p-6">

          <div className="flex items-center justify-between gap-4 mb-5">
            <div className="min-w-0">
              <h2 className="font-bold text-lg truncate">
                {selectedDocument.original_filename}
              </h2>

              <p className="text-sm text-gray-500">
                Extracted document text
              </p>
            </div>

            <button
              onClick={() => setSelectedDocument(null)}
              className="p-2 rounded-lg hover:bg-gray-100"
              title="Close document"
            >
              <X size={20} />
            </button>
          </div>

          <div className="max-h-96 overflow-y-auto whitespace-pre-wrap text-sm leading-7 text-gray-700 bg-gray-50 rounded-xl p-5">
            {selectedDocument.extracted_text}
          </div>

        </div>
      )}

    </div>
  );
}

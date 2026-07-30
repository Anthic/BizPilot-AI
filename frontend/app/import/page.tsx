'use client';

import { useState, useRef, useCallback } from 'react';
import { Upload, FileText, CheckCircle, AlertCircle } from 'lucide-react';
import Navbar from '@/components/Navbar';
import { uploadCSVFile } from '@/lib/api';
import { UploadResponse } from '@/types';

type UploadState = 'idle' | 'uploading' | 'success' | 'error';

export default function ImportPage() {
  const [dragOver,     setDragOver]     = useState(false);
  const [uploadState,  setUploadState]  = useState<UploadState>('idle');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [result,       setResult]       = useState<UploadResponse | null>(null);
  const [errMsg,       setErrMsg]       = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(async (file: File) => {
    if (!file.name.endsWith('.csv') && !file.name.endsWith('.xlsx')) {
      setErrMsg('Only CSV or XLSX files are supported.');
      setUploadState('error');
      return;
    }
    setSelectedFile(file);
    setUploadState('uploading');
    setErrMsg('');
    setResult(null);

    try {
      const data = await uploadCSVFile(file);
      setResult(data);
      setUploadState('success');
    } catch {
      setErrMsg('Upload failed. Make sure the backend is running and you are logged in.');
      setUploadState('error');
    }
  }, []);

  function onDrop(e: React.DragEvent) {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }

  function onFileInput(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  }

  function reset() {
    setUploadState('idle');
    setSelectedFile(null);
    setResult(null);
    setErrMsg('');
    if (fileInputRef.current) fileInputRef.current.value = '';
  }

  return (
    <>
      <Navbar />
      <div className="page-container">
        <div className="page-header">
          <h1 className="page-title">Import Sales Data</h1>
          <p className="page-subtitle">
            Upload your shop&apos;s CSV or Excel file to populate the dashboard with real data.
          </p>
        </div>

        {/* Drop zone */}
        <div
          className={`drop-zone ${dragOver ? 'drag-over' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={onDrop}
          onClick={() => fileInputRef.current?.click()}
          role="button"
          tabIndex={0}
          id="csv-drop-zone"
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,.xlsx"
            style={{ display: 'none' }}
            onChange={onFileInput}
            id="csv-file-input"
          />

          {uploadState === 'uploading' ? (
            <>
              <div className="drop-zone-icon"><span className="spinner" style={{ width: 40, height: 40, borderWidth: 3 }} /></div>
              <p className="drop-zone-title">Uploading {selectedFile?.name}...</p>
              <p className="drop-zone-sub">Processing your data</p>
            </>
          ) : (
            <>
              <div className="drop-zone-icon">
                <Upload size={48} />
              </div>
              <p className="drop-zone-title">
                {selectedFile ? selectedFile.name : 'Drag & drop your CSV / Excel file'}
              </p>
              <p className="drop-zone-sub">
                or click to browse &nbsp;·&nbsp; Supported: .csv, .xlsx
              </p>
            </>
          )}
        </div>

        {/* Result */}
        {result && uploadState === 'success' && (
          <div className={`upload-result ${result.rows_failed > 0 ? 'has-errors' : 'success'}`}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
              {result.rows_failed === 0
                ? <CheckCircle size={18} color="var(--success)" />
                : <AlertCircle size={18} color="var(--warning)" />}
              <strong style={{ fontSize: 15, color: 'var(--text-primary)' }}>
                {result.rows_failed === 0 ? 'Import complete!' : 'Import completed with warnings'}
              </strong>
            </div>

            <div className="result-stat">
              <span>Rows processed</span>
              <span>{result.rows_processed}</span>
            </div>
            <div className="result-stat">
              <span>Rows failed</span>
              <span style={{ color: result.rows_failed > 0 ? 'var(--warning)' : 'var(--success)' }}>
                {result.rows_failed}
              </span>
            </div>

            {result.errors.length > 0 && (
              <div className="error-list">
                <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6 }}>Errors:</p>
                {result.errors.map((e, i) => (
                  <div key={i} className="error-item">{e}</div>
                ))}
              </div>
            )}

            <button
              onClick={reset}
              className="btn-primary"
              style={{ marginTop: 16, maxWidth: 200 }}
            >
              Upload another file
            </button>
          </div>
        )}

        {uploadState === 'error' && (
          <div className="upload-result" style={{ borderColor: 'var(--danger)', marginTop: 24 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              <AlertCircle size={18} color="var(--danger)" />
              <strong style={{ color: 'var(--danger)' }}>Upload failed</strong>
            </div>
            <p style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{errMsg}</p>
            <button onClick={reset} className="btn-primary" style={{ marginTop: 16, maxWidth: 200 }}>
              Try again
            </button>
          </div>
        )}

        {/* Format hint */}
        <div className="card" style={{ marginTop: 28 }}>
          <div style={{ display: 'flex', gap: 12, alignItems: 'flex-start' }}>
            <FileText size={18} color="var(--accent)" style={{ flexShrink: 0, marginTop: 2 }} />
            <div>
              <p style={{ fontWeight: 600, fontSize: 14, marginBottom: 6 }}>Expected CSV format</p>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
                Recommended columns: <code>date</code>, <code>product_name</code>, <code>quantity</code>,
                <code>price</code>, <code>customer_name</code>, <code>payment_method</code>.
                <br />
                Column names don&apos;t have to match exactly — the backend normalizes them automatically.
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

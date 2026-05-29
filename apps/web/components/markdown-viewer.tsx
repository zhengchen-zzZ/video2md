"use client";

interface MarkdownViewerProps {
  content: string;
}

export function MarkdownViewer({ content }: MarkdownViewerProps) {
  return (
    <div className="prose prose-slate max-w-none">
      <pre className="whitespace-pre-wrap font-mono text-sm leading-relaxed bg-white p-6 rounded-lg border">
        {content}
      </pre>
    </div>
  );
}

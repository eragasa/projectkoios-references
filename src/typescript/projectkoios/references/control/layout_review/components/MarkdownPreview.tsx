import ReactMarkdown from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";

export function MarkdownPreview({ markdown }: { readonly markdown: string }) {
  return (
    <div className="markdown-preview">
      <ReactMarkdown
        components={{
          a: ({ children, ...properties }) => (
            <a {...properties} rel="noreferrer" target="_blank">
              {children}
            </a>
          ),
        }}
        rehypePlugins={[[rehypeKatex, { strict: "warn", trust: false }]]}
        remarkPlugins={[remarkGfm, remarkMath]}
        skipHtml
      >
        {markdown || "_Empty corrected transcript_"}
      </ReactMarkdown>
    </div>
  );
}

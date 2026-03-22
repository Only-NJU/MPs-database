type Props = { children: string; title?: string };

export function ErrorPanel({ children, title = "错误" }: Props) {
  return (
    <div className="error-panel" role="alert">
      <strong className="error-panel__title">{title}</strong>
      <pre className="error-panel__body">{children}</pre>
    </div>
  );
}

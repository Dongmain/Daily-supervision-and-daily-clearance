type Props = {
  tone: "ok" | "warn" | "danger" | "neutral";
  children: string;
};

export function StatusBadge({ tone, children }: Props) {
  return <span className={`status-badge ${tone}`}>{children}</span>;
}


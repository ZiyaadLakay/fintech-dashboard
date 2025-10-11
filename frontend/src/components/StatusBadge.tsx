import { Badge } from "./ui/badge";

interface StatusBadgeProps {
  status: "pending" | "processing" | "completed" | "failed";
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const statusConfig = {
    pending: {
      label: "Pending",
      className: "bg-[#FEF3C7] text-[#92400E] border-[#FDE68A] hover:bg-[#FEF3C7]",
    },
    processing: {
      label: "Processing",
      className: "bg-[#DBEAFE] text-[#1E40AF] border-[#BFDBFE] hover:bg-[#DBEAFE]",
    },
    completed: {
      label: "Completed",
      className: "bg-[#D1FAE5] text-[#065F46] border-[#A7F3D0] hover:bg-[#D1FAE5]",
    },
    failed: {
      label: "Failed",
      className: "bg-[#FEE2E2] text-[#991B1B] border-[#FECACA] hover:bg-[#FEE2E2]",
    },
  };

  const config = statusConfig[status];

  return (
    <Badge variant="outline" className={config.className}>
      {config.label}
    </Badge>
  );
}

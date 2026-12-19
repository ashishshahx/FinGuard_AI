import {
  BarChart3,
  LayoutDashboard,
  Lightbulb,
  Network,
  ShieldAlert,
  Upload,
  type LucideProps,
} from "lucide-react";
import type { NavIconKey } from "@/config/navigation";

const ICON_MAP = {
  overview: LayoutDashboard,
  upload: Upload,
  eda: BarChart3,
  prediction: ShieldAlert,
  graph: Network,
  explainability: Lightbulb,
} as const;

export function NavIcon({
  name,
  ...props
}: { name: NavIconKey } & LucideProps) {
  const IconComponent = ICON_MAP[name];
  return <IconComponent {...props} />;
}

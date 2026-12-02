import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
  {
    variants: {
      variant: {
        default: "border-transparent bg-primary text-primary-foreground shadow",
        secondary:
          "border-transparent bg-secondary text-secondary-foreground",
        destructive:
          "border-transparent bg-destructive text-destructive-foreground shadow",
        outline: "text-foreground",
        success: "border-success bg-success-surface text-success",
        warning: "border-warning bg-warning-surface text-warning",
        info: "border-info bg-info-surface text-info",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  },
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>, VariantProps<typeof badgeVariants> {
  metadata?: boolean;
}

function Badge({ className, variant, metadata = false, ...props }: BadgeProps) {
  const classes = cn(badgeVariants({ variant }), className);
  // Opt-in: remove the default size after merging, then apply the custom size token.
  // Tailwind Merge does not classify text-meta as a font-size utility.
  const resolved = metadata
    ? classes
        .split(" ")
        .filter((name) => name !== "text-xs")
        .concat("text-meta")
        .join(" ")
    : classes;
  return <div className={resolved} data-wd-meta-badge={metadata ? "true" : undefined} {...props} />;
}

export { Badge, badgeVariants };

import { mergeProps } from "@base-ui/react/merge-props"
import { useRender } from "@base-ui/react/use-render"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "cn"

const badgeVariants = cva(
  "group/badge inline-flex h-6 w-fit shrink-0 items-center justify-center gap-1 overflow-hidden rounded-full border border-transparent px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap transition-all focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 has-data-[icon=inline-end]:pr-2 has-data-[icon=inline-start]:pl-2 aria-invalid:border-destructive aria-invalid:ring-destructive/20 [&>svg]:pointer-events-none [&>svg]:size-3.5!",
  {
    variants: {
      variant: {
        default:
          "bg-[var(--accent-strong)] text-[var(--surface)] [a]:hover:bg-[var(--accent-deep)]",
        secondary:
          "bg-[var(--accent-soft)] text-[var(--accent-deep)] [a]:hover:bg-[var(--color-14)]",
        destructive:
          "bg-[var(--status-fraud-muted)] text-[var(--status-fraud)] border-[var(--status-fraud-border)] focus-visible:ring-destructive/20 [a]:hover:bg-[var(--color-12)]",
        outline:
          "border-border bg-[var(--surface)] text-foreground [a]:hover:bg-[var(--accent-soft)] [a]:hover:text-[var(--accent-deep)]",
        ghost:
          "hover:bg-[var(--accent-soft)] hover:text-[var(--accent-deep)]",
        link: "text-[var(--accent-strong)] underline-offset-4 hover:underline",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
)

function Badge({
  className,
  variant = "default",
  render,
  ...props
}: useRender.ComponentProps<"span"> & VariantProps<typeof badgeVariants>) {
  return useRender({
    defaultTagName: "span",
    props: mergeProps<"span">(
      {
        className: cn(badgeVariants({ variant }), className),
      },
      props
    ),
    render,
    state: {
      slot: "badge",
      variant,
    },
  })
}

export { Badge, badgeVariants }

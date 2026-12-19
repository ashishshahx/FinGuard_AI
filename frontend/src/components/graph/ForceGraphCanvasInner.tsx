"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import ForceGraph2D, {
  type ForceGraphMethods,
  type LinkObject,
  type NodeObject,
} from "react-force-graph-2d";
import { Maximize2, RotateCcw, ZoomIn, ZoomOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import type {
  GraphEdgeItem,
  GraphLayoutType,
  GraphNodeItem,
} from "@/types/api";

export interface CanvasNode extends GraphNodeItem {
  fx?: number;
  fy?: number;
}

export interface CanvasLink {
  source: string | CanvasNode;
  target: string | CanvasNode;
  relationship_count: number;
  shared_entities: string[];
}

export interface ForceGraphCanvasProps {
  nodes: GraphNodeItem[];
  links: GraphEdgeItem[];
  layout?: GraphLayoutType;
  selectedNodeId?: string | null;
  targetNodeId?: string | null;
  highlightedNodeIds?: Set<string>;
  highlightedEdgeKeys?: Set<string>;
  showLabels?: boolean;
  highlightSuspiciousEdges?: boolean;
  colorScheme?: "brand" | "semantic";
  height?: number;
  onSelectNode?: (nodeId: string | null) => void;
}

function resolveEndpointId(endpoint: string | CanvasNode | undefined): string {
  if (!endpoint) return "";
  if (typeof endpoint === "string") return endpoint;
  return String(endpoint.id ?? "");
}

function edgeKey(a: string, b: string): string {
  return a < b ? `${a}::${b}` : `${b}::${a}`;
}

export default function ForceGraphCanvasInner({
  nodes,
  links,
  layout = "spring",
  selectedNodeId = null,
  targetNodeId = null,
  highlightedNodeIds,
  highlightedEdgeKeys,
  showLabels = false,
  highlightSuspiciousEdges = true,
  colorScheme = "brand",
  height = 520,
  onSelectNode,
}: ForceGraphCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const graphRef = useRef<
    ForceGraphMethods<NodeObject<CanvasNode>, LinkObject<CanvasNode, CanvasLink>> | undefined
  >(undefined);
  const [width, setWidth] = useState<number>(640);
  const [hoveredNode, setHoveredNode] = useState<CanvasNode | null>(null);
  const [hoveredLink, setHoveredLink] = useState<CanvasLink | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const updateWidth = () => {
      const next = Math.max(280, Math.floor(el.clientWidth));
      setWidth(next);
    };
    updateWidth();
    const observer = new ResizeObserver(updateWidth);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const fixedLayout = layout !== "spring";
  const layoutScale = fixedLayout ? 190 : 215;

  const graphData = useMemo(() => {
    const mappedNodes: NodeObject<CanvasNode>[] = nodes.map((n) => {
      const sx = n.x * layoutScale;
      const sy = n.y * layoutScale;
      return fixedLayout
        ? { ...n, x: sx, y: sy, fx: sx, fy: sy }
        : { ...n, x: sx, y: sy };
    });
    const mappedLinks: LinkObject<CanvasNode, CanvasLink>[] = links.map((l) => ({
      ...l,
    }));
    return { nodes: mappedNodes, links: mappedLinks };
  }, [nodes, links, fixedLayout, layoutScale]);

  const fraudNodeSet = useMemo(() => {
    const set = new Set<string>();
    for (const n of nodes) {
      if (n.is_fraud === 1) set.add(n.id);
    }
    return set;
  }, [nodes]);

  const activeFocusId = hoveredNode?.id ?? selectedNodeId ?? targetNodeId ?? null;

  const connectedToFocus = useMemo(() => {
    const set = new Set<string>();
    if (!activeFocusId) return set;
    set.add(activeFocusId);
    for (const l of links) {
      if (l.source === activeFocusId) set.add(l.target);
      if (l.target === activeFocusId) set.add(l.source);
    }
    return set;
  }, [activeFocusId, links]);

  const fitView = useCallback(() => {
    graphRef.current?.zoomToFit(320, 44);
  }, []);

  useEffect(() => {
    if (graphData.nodes.length === 0) return;
    const timer = setTimeout(() => {
      graphRef.current?.zoomToFit(300, 44);
    }, fixedLayout ? 60 : 420);
    return () => clearTimeout(timer);
  }, [graphData, fixedLayout]);

  useEffect(() => {
    if (!selectedNodeId || !graphRef.current) return;
    const match = graphData.nodes.find((n) => n.id === selectedNodeId);
    if (match && typeof match.x === "number" && typeof match.y === "number") {
      graphRef.current.centerAt(match.x, match.y, 350);
    }
  }, [selectedNodeId, graphData.nodes]);

  const handleZoomIn = () => {
    const fg = graphRef.current;
    if (!fg) return;
    fg.zoom(fg.zoom() * 1.35, 220);
  };

  const handleZoomOut = () => {
    const fg = graphRef.current;
    if (!fg) return;
    fg.zoom(Math.max(0.15, fg.zoom() / 1.35), 220);
  };

  const drawNode = useCallback(
    (
      rawNode: NodeObject<CanvasNode>,
      ctx: CanvasRenderingContext2D,
      globalScale: number
    ) => {
      const node = rawNode as CanvasNode;
      const x = node.x ?? 0;
      const y = node.y ?? 0;
      const baseRadius = Math.min(
        11,
        Math.max(4.5, 4.2 + Math.sqrt(node.degree || 1) * 1.15)
      );

      const isTarget = Boolean(targetNodeId && node.id === targetNodeId);
      const isSelected = Boolean(selectedNodeId && node.id === selectedNodeId);
      const isHovered = Boolean(hoveredNode && node.id === hoveredNode.id);
      const isImportant = Boolean(highlightedNodeIds?.has(node.id));
      const radius = isTarget || isSelected ? baseRadius + 2.2 : baseRadius;
      const dimmed =
        activeFocusId !== null &&
        !connectedToFocus.has(node.id) &&
        !isImportant;

      ctx.save();
      ctx.globalAlpha = dimmed ? 0.22 : 1;

      if (isTarget || isSelected || isHovered || isImportant) {
        ctx.beginPath();
        ctx.arc(x, y, radius + 3.8, 0, 2 * Math.PI, false);
        ctx.fillStyle = isTarget
          ? "rgba(245, 158, 11, 0.26)"
          : isSelected || isHovered
          ? "rgba(91, 83, 200, 0.24)"
          : "rgba(55, 138, 221, 0.22)";
        ctx.fill();
        ctx.lineWidth = (isTarget || isSelected ? 2.1 : 1.6) / Math.sqrt(globalScale);
        ctx.strokeStyle = isTarget
          ? "#D97706"
          : isSelected || isHovered
          ? "#5B53C8"
          : "#378ADD";
        ctx.stroke();
      }

      const safeFill = colorScheme === "semantic" ? "#16A34A" : "#5B53C8";
      const fraudFill = colorScheme === "semantic" ? "#DC2626" : "#9C36B5";
      const safeStroke = colorScheme === "semantic" ? "#DCFCE7" : "#FFFFFF";
      const fraudStroke = colorScheme === "semantic" ? "#FEE2E2" : "#F3C1D3";

      ctx.beginPath();
      ctx.arc(x, y, radius, 0, 2 * Math.PI, false);
      ctx.fillStyle = node.is_fraud === 1 ? fraudFill : safeFill;
      ctx.fill();
      ctx.lineWidth = 1.4 / Math.sqrt(globalScale);
      ctx.strokeStyle = node.is_fraud === 1 ? fraudStroke : safeStroke;
      ctx.stroke();

      if (showLabels || isTarget || isSelected || isHovered) {
        const fontSize = Math.max(10, 11.5 / Math.sqrt(globalScale));
        const label =
          isTarget || isSelected ? `Selected: ${node.id}` : node.id;
        ctx.font = `600 ${fontSize}px "JetBrains Mono", ui-monospace, SFMono-Regular, monospace`;
        ctx.textAlign = "center";
        ctx.textBaseline = "top";
        ctx.lineWidth = 3.2 / Math.sqrt(globalScale);
        ctx.strokeStyle = "#FFFFFF";
        ctx.strokeText(label, x, y + radius + 4);
        ctx.fillStyle = "#0F0E16";
        ctx.fillText(label, x, y + radius + 4);
      }

      ctx.restore();
    },
    [
      activeFocusId,
      colorScheme,
      connectedToFocus,
      highlightedNodeIds,
      hoveredNode,
      selectedNodeId,
      showLabels,
      targetNodeId,
    ]
  );

  const getLinkColor = useCallback(
    (link: LinkObject<CanvasNode, CanvasLink>) => {
      const src = resolveEndpointId(link.source);
      const dst = resolveEndpointId(link.target);
      const key = edgeKey(src, dst);

      if (highlightedEdgeKeys?.has(key)) {
        return "rgba(246, 200, 95, 0.92)";
      }
      if (activeFocusId && (src === activeFocusId || dst === activeFocusId)) {
        return "rgba(91, 83, 200, 0.85)";
      }
      if (
        highlightSuspiciousEdges &&
        (fraudNodeSet.has(src) || fraudNodeSet.has(dst))
      ) {
        return colorScheme === "semantic"
          ? "rgba(220, 38, 38, 0.42)"
          : "rgba(156, 54, 181, 0.48)";
      }
      return colorScheme === "semantic"
        ? "rgba(148, 163, 184, 0.36)"
        : "rgba(163, 161, 179, 0.45)";
    },
    [
      activeFocusId,
      colorScheme,
      fraudNodeSet,
      highlightSuspiciousEdges,
      highlightedEdgeKeys,
    ]
  );

  const getLinkWidth = useCallback(
    (link: LinkObject<CanvasNode, CanvasLink>) => {
      const src = resolveEndpointId(link.source);
      const dst = resolveEndpointId(link.target);
      const key = edgeKey(src, dst);
      if (highlightedEdgeKeys?.has(key)) return 2.4;
      if (activeFocusId && (src === activeFocusId || dst === activeFocusId)) {
        return 1.8;
      }
      return colorScheme === "semantic" ? 0.85 : 1;
    },
    [activeFocusId, colorScheme, highlightedEdgeKeys]
  );

  return (
    <div
      ref={containerRef}
      className="relative w-full overflow-hidden rounded-[18px] border border-border bg-[var(--bg)]"
      style={{ height }}
    >
      {/* Top-Right Controls */}
      <div className="absolute top-3 right-3 z-10 flex items-center gap-1 rounded-lg border border-border bg-white/95 p-1 shadow-md backdrop-blur-sm">
        <Button
          type="button"
          variant="ghost"
          size="icon-xs"
          onClick={handleZoomIn}
          aria-label="Zoom in"
          title="Zoom in"
        >
          <ZoomIn className="size-3.5" />
        </Button>
        <Button
          type="button"
          variant="ghost"
          size="icon-xs"
          onClick={handleZoomOut}
          aria-label="Zoom out"
          title="Zoom out"
        >
          <ZoomOut className="size-3.5" />
        </Button>
        <Button
          type="button"
          variant="ghost"
          size="icon-xs"
          onClick={fitView}
          aria-label="Reset zoom and center graph"
          title="Reset view"
        >
          <Maximize2 className="size-3.5" />
        </Button>
        {onSelectNode && selectedNodeId && (
          <Button
            type="button"
            variant="ghost"
            size="icon-xs"
            onClick={() => onSelectNode(null)}
            aria-label="Clear node selection"
            title="Clear selection"
          >
            <RotateCcw className="size-3.5" />
          </Button>
        )}
      </div>

      {/* Bottom-Left Legend */}
      <div className="pointer-events-none absolute bottom-3 left-3 z-10 flex flex-wrap items-center gap-3 rounded-full border border-border bg-[var(--surface)]/95 px-3.5 py-1.5 text-xs text-muted-foreground shadow-sm backdrop-blur-sm">
        <span className="flex items-center gap-1.5">
          <span
            className={
              colorScheme === "semantic"
                ? "size-2.5 rounded-full bg-green-600"
                : "size-2.5 rounded-full bg-[var(--accent-strong)]"
            }
          />
          Safe
        </span>
        <span className="flex items-center gap-1.5">
          <span
            className={
              colorScheme === "semantic"
                ? "size-2.5 rounded-full bg-red-600"
                : "size-2.5 rounded-full bg-[var(--color-5)]"
            }
          />
          {colorScheme === "semantic" ? "Confirmed Fraud" : "Fraud"}
        </span>
        {targetNodeId && (
          <span className="flex items-center gap-1.5">
            <span className="size-2.5 rounded-full border-2 border-amber-600 bg-amber-200/70" />
            Selected Payment
          </span>
        )}
        {selectedNodeId && !targetNodeId && (
          <span className="flex items-center gap-1.5">
            <span className="size-2.5 rounded-full border border-[var(--accent-strong)] bg-[var(--accent-soft)]" />
            Selected
          </span>
        )}
      </div>

      {/* Hover Tooltip Overlay */}
      {(hoveredNode || hoveredLink) && (
        <div className="pointer-events-none absolute top-3 left-3 z-10 max-w-xs rounded-xl border border-border bg-white/95 px-3.5 py-2.5 text-[13px] shadow-md backdrop-blur-sm">
          {hoveredNode ? (
            <div className="space-y-1">
              <div className="flex items-center justify-between gap-3">
                <span className="font-mono font-semibold text-foreground">
                  Payment {hoveredNode.id}
                </span>
                <span
                  className={
                    hoveredNode.is_fraud === 1
                      ? "font-semibold text-red-600"
                      : "font-semibold text-green-700"
                  }
                >
                  {hoveredNode.is_fraud === 1 ? "Confirmed Fraud" : "Safe"}
                </span>
              </div>
              <p className="text-xs text-muted-foreground">
                Connections: {hoveredNode.degree}
                {hoveredNode.entity_value
                  ? ` · Shared value: ${hoveredNode.entity_value}`
                  : ""}
              </p>
            </div>
          ) : hoveredLink ? (
            <div className="space-y-0.5">
              <p className="font-mono text-xs font-medium text-foreground">
                Payment {resolveEndpointId(hoveredLink.source)} &harr; Payment{" "}
                {resolveEndpointId(hoveredLink.target)}
              </p>
              <p className="text-xs text-muted-foreground">
                Connected by:{" "}
                {hoveredLink.shared_entities?.join(", ") ||
                  `${hoveredLink.relationship_count} shared match`}
              </p>
            </div>
          ) : null}
        </div>
      )}

      <ForceGraph2D
        ref={graphRef}
        width={width}
        height={height}
        graphData={graphData}
        backgroundColor="#F7F6F2"
        cooldownTicks={fixedLayout ? 0 : 90}
        enableNodeDrag={!fixedLayout}
        nodeCanvasObject={drawNode}
        nodePointerAreaPaint={(rawNode, color, ctx) => {
          const node = rawNode as CanvasNode;
          ctx.fillStyle = color;
          ctx.beginPath();
          ctx.arc(node.x ?? 0, node.y ?? 0, 9, 0, 2 * Math.PI, false);
          ctx.fill();
        }}
        linkColor={getLinkColor}
        linkWidth={getLinkWidth}
        onNodeHover={(node) => {
          setHoveredNode((node as CanvasNode | null) ?? null);
          if (node) setHoveredLink(null);
        }}
        onLinkHover={(link) => {
          setHoveredLink((link as CanvasLink | null) ?? null);
        }}
        onNodeClick={(node) => {
          const id = (node as CanvasNode).id;
          onSelectNode?.(id ?? null);
        }}
        onBackgroundClick={() => onSelectNode?.(null)}
      />
    </div>
  );
}

import {
  ShapeType,
  type DrawingStyle,
  type ImageAnnotation,
  type Rectangle,
} from "@annotorious/react";
import type { BoundingBox, ReviewPage } from "../contracts";
import type { EditorState } from "../application/editor";

export function annotationFromBox(
  blockId: string,
  box: BoundingBox,
): ImageAnnotation {
  const [x1, y1, x2, y2] = box;
  const selector: Rectangle = {
    type: ShapeType.RECTANGLE,
    geometry: {
      x: x1,
      y: y1,
      w: x2 - x1,
      h: y2 - y1,
      bounds: { minX: x1, minY: y1, maxX: x2, maxY: y2 },
    },
  };
  return {
    id: blockId,
    bodies: [],
    target: { annotation: blockId, selector },
  };
}

export function annotationsFromEditor(
  page: ReviewPage,
  state: EditorState,
): readonly ImageAnnotation[] {
  return page.blocks
    .filter((block) => !state.removed.has(block.block_id))
    .map((block) => {
      const edited = state.blocks.get(block.block_id);
      return annotationFromBox(
        block.block_id,
        edited?.box ?? block.bounding_box_pixels,
      );
    });
}

export function boxFromAnnotation(
  annotation: ImageAnnotation,
): BoundingBox | null {
  const selector = annotation.target.selector;
  if (selector.type !== ShapeType.RECTANGLE) return null;
  const { x, y, w, h } = (selector as Rectangle).geometry;
  return [x, y, x + w, y + h];
}

export function annotationStyle(
  state: EditorState,
  annotation: ImageAnnotation,
): DrawingStyle {
  const attached = state.attachments.has(annotation.id);
  const active = state.activeId === annotation.id;
  return {
    fill: attached ? "#85c1e9" : "#f4d03f",
    fillOpacity: attached ? 0.2 : 0.14,
    stroke: active ? "#111111" : attached ? "#2471a3" : "#c0392b",
    strokeOpacity: 1,
    strokeWidth: active ? 4 : 2,
  };
}

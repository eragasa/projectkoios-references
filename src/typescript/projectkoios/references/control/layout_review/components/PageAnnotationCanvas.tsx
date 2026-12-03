import {
  ImageAnnotator,
  type AnnotoriousImageAnnotator,
  type ImageAnnotation,
  useAnnotator,
} from "@annotorious/react";
import { useEffect } from "react";
import {
  annotationStyle,
  annotationsFromEditor,
  boxFromAnnotation,
} from "../annotation/annotorious";
import type { BoundingBox, ReviewPage } from "../contracts";
import type { EditorState } from "../application/editor";

interface PageAnnotationCanvasProps {
  readonly editor: EditorState;
  readonly onActivate: (blockId: string | null) => void;
  readonly onBoxChange: (blockId: string, box: BoundingBox) => void;
  readonly onRemove: (blockId: string) => void;
  readonly page: ReviewPage;
}

function AnnotationSynchronizer({
  editor,
  onActivate,
  onBoxChange,
  onRemove,
  page,
}: PageAnnotationCanvasProps) {
  const annotator = useAnnotator<AnnotoriousImageAnnotator>();

  useEffect(() => {
    if (!annotator) return;
    annotator.setAnnotations([...annotationsFromEditor(page, editor)]);
  }, [annotator, editor.blocks, editor.removed, page]);

  useEffect(() => {
    if (!annotator) return;
    if (editor.activeId) {
      annotator.setSelected(editor.activeId, true);
    } else {
      annotator.setSelected();
    }
  }, [annotator, editor.activeId]);

  useEffect(() => {
    if (!annotator) return;
    const update = (annotation: ImageAnnotation) => {
      const box = boxFromAnnotation(annotation);
      if (box) onBoxChange(annotation.id, box);
    };
    const remove = (annotation: ImageAnnotation) => onRemove(annotation.id);
    const select = (annotations: ImageAnnotation[]) =>
      onActivate(annotations[0]?.id ?? null);
    annotator.on("updateAnnotation", update);
    annotator.on("deleteAnnotation", remove);
    annotator.on("selectionChanged", select);
    return () => {
      annotator.off("updateAnnotation", update);
      annotator.off("deleteAnnotation", remove);
      annotator.off("selectionChanged", select);
    };
  }, [annotator, onActivate, onBoxChange, onRemove]);

  return null;
}

export function PageAnnotationCanvas(props: PageAnnotationCanvasProps) {
  return (
    <div className="page-pane">
      <ImageAnnotator
        autoSave
        containerClassName="annotation-canvas"
        drawingEnabled={false}
        style={(annotation) => annotationStyle(props.editor, annotation)}
      >
        <img
          alt="Exact private page evidence"
          className="page-image"
          src={props.page.image_url}
        />
      </ImageAnnotator>
      <AnnotationSynchronizer {...props} />
    </div>
  );
}

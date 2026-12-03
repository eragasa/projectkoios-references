export type BoundingBox = readonly [number, number, number, number];

export interface ReviewOverlap {
  readonly block_id: string;
  readonly evidence: string;
  readonly intersection_ratio: number;
}

export interface ReviewBlock {
  readonly ambiguity_evidence: readonly string[];
  readonly block_id: string;
  readonly block_type: string;
  readonly bounding_box_pixels: BoundingBox;
  readonly order_index: number;
  readonly overlaps: readonly ReviewOverlap[];
  readonly text: string;
}

export interface ReviewPage {
  readonly ambiguity_evidence: readonly string[];
  readonly blocks: readonly ReviewBlock[];
  readonly image: {
    readonly byte_size: number;
    readonly height: number;
    readonly media_type: "image/png";
    readonly sha256: string;
    readonly width: number;
  };
  readonly image_url: string;
  readonly page_id: string;
  readonly page_index: number;
  readonly result_id: string;
  readonly warnings: readonly string[];
}

export interface ReviewView {
  readonly attachment_roles: readonly string[];
  readonly block_types: readonly string[];
  readonly contract: string;
  readonly decision_head: {
    readonly sequence: number;
    readonly sha256: string | null;
  };
  readonly machine_id: string;
  readonly packet_sha256: string;
  readonly pages: readonly ReviewPage[];
  readonly source_id: string;
  readonly version: "0.3.0";
}

export interface BlockUpdateValue {
  readonly block_id: string;
  readonly block_type: string;
  readonly bounding_box_pixels: BoundingBox;
  readonly replacement_markdown: string | null;
}

export interface AttachmentValue {
  readonly child_block_ids: readonly string[];
  readonly parent_block_id: string;
  readonly role: string;
}

export type DecisionAction = "confirm" | "correct" | "reject";

export interface DecisionRequest {
  readonly action: DecisionAction;
  readonly attachments: readonly AttachmentValue[];
  readonly block_updates: readonly BlockUpdateValue[];
  readonly expected_packet_sha256: string;
  readonly expected_previous_decision_sha256: string | null;
  readonly expected_previous_sequence: number;
  readonly notes: string;
  readonly ordered_block_ids: readonly string[];
  readonly page_id: string;
  readonly removed_block_ids: readonly string[];
  readonly reviewer_id: string;
}

export interface DecisionResponse {
  readonly decision_head: {
    readonly sequence: number;
    readonly sha256: string;
  };
  readonly sequence: number;
  readonly sha256: string;
}

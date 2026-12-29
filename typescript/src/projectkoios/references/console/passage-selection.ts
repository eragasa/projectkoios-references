/** A local passage draft. Selecting one does not authorize transmission. */
export interface SelectedPassage {
  readonly bindingId: string;
  readonly sourceRevision: string;
  readonly passage: string;
}

export const MAX_PASSAGE_LENGTH = 20_000;
export const MAX_SOURCE_REVISION_LENGTH = 512;

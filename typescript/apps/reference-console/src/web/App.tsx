import { useState } from "react";

import { BibliographyWorkspace } from "@projectkoios/references-workspace/console/BibliographyWorkspace";
import { ExtractionWarningReviewWorkspace } from "@projectkoios/references-workspace/console/ExtractionWarningReviewWorkspace";
import { HttpBibliographyProcessor } from "@projectkoios/references-workspace/console/bibliography-processing";
import type { SelectedPassage } from "@projectkoios/references-workspace/console/passage-selection";
import { WORKSPACE_PACKAGES } from "@projectkoios/references-workspace/console/workspace-packages";

import { IngestionActivity } from "./IngestionActivity.js";
import { PiInteractionPanel } from "./PiInteractionPanel.js";

const bibliographyProcessor = new HttpBibliographyProcessor();

export function App() {
  const [attachedPassage, setAttachedPassage] = useState<SelectedPassage | null>(null);
  return (
    <main>
      <p className="eyebrow">Project Koios</p>
      <h1>References console</h1>
      <p>Inspect saved processing for the exact PDF bound to a reference.</p>
      <details>
        <summary>Workspace package roots</summary>
        <ul aria-label="Active package roots">
          {WORKSPACE_PACKAGES.map((value) => (
            <li key={value.distribution}>
              <strong>{value.distribution}</strong>: {value.namespace}
            </li>
          ))}
        </ul>
      </details>
      <BibliographyWorkspace processor={bibliographyProcessor} />
      <ExtractionWarningReviewWorkspace />
      <IngestionActivity onAttachPassage={setAttachedPassage} />
      <PiInteractionPanel attachedPassage={attachedPassage} />
    </main>
  );
}

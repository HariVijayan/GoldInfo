import { Download } from "lucide-react";
/**
 * Run details and downloadable files, shared by every function.
 */
import { Database } from "lucide-react";
import { Fragment, useState } from "react";

import type { ArtifactFile, RunDetailItem } from "../../types/shared/artifactTypes";
import { downloadArtifactFile, formatFileSize } from "../../utils/shared/artifactFiles";
import { CollapsiblePanel } from "./CollapsiblePanel";
import { describeFile, tr, tv, trx, useLanguage } from "../../i18n/translate";

type DetailsTab = "files" | "run-details";

type MetadataPanelProps = {
  /** Must be unique on the page: both tabs stay mounted at the same time. */
  panelId: string;
  artifactFiles: ArtifactFile[];
  runDetails: RunDetailItem[] | null;
  isRunning: boolean;
};

export function MetadataPanel({ panelId, artifactFiles, runDetails, isRunning }: MetadataPanelProps) {
  useLanguage();
  const [isExpanded, setIsExpanded] = useState(false);
  const [activeTab, setActiveTab] = useState<DetailsTab>("files");
  const visibleTab: DetailsTab = runDetails ? activeTab : "files";

  const fileCountLabel = `${artifactFiles.length} downloadable ${
    artifactFiles.length === 1 ? "file" : "files"
  }`;

  return (
    <CollapsiblePanel
      panelId={panelId}
      title={<span className="panel-title"><Database aria-hidden="true" />{tr("MetadataPanel.metadata")}</span>}
      summary={isRunning ? tr("MetadataPanel.soFar", [fileCountLabel]) : fileCountLabel}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    ><div className="tab-list" role="tablist" aria-label={tr("MetadataPanel.metadataSections")}><button
          type="button"
          role="tab"
          id={`${panelId}-tab-files`}
          aria-selected={visibleTab === "files"}
          aria-controls={`${panelId}-panel-files`}
          className="tab-button"
          onClick={() => setActiveTab("files")}
        >{trx("MetadataPanel.files", [tv(artifactFiles.length)])}</button>{runDetails && (
          <button
            type="button"
            role="tab"
            id={`${panelId}-tab-run-details`}
            aria-selected={visibleTab === "run-details"}
            aria-controls={`${panelId}-panel-run-details`}
            className="tab-button"
            onClick={() => setActiveTab("run-details")}
          >{tr("MetadataPanel.runDetails")}</button>
        )}</div>{visibleTab === "files" && (
        <div role="tabpanel" id={`${panelId}-panel-files`} aria-labelledby={`${panelId}-tab-files`}><p className="tab-intro">{trx("MetadataPanel.theDataBehindTheResults", [tv(isRunning && " More files appear as the agent works.")])}</p><ul className="file-list">{artifactFiles.map((artifactFile) => (
              <li key={artifactFile.filename} className="file-row"><div className="file-info"><span className="file-name">{tv(artifactFile.filename)}</span><span className="file-description">{describeFile(artifactFile.filename, artifactFile.description)}</span><small>{tv(artifactFile.row_count !== null && `${artifactFile.row_count} rows, `)}{tv(formatFileSize(artifactFile))}</small></div><button
                  type="button"
                  className="secondary-button file-download-button"
                  onClick={() => downloadArtifactFile(artifactFile)}
                  aria-label={tr("MetadataPanel.download", [artifactFile.filename])}
                ><Download aria-hidden="true" />{tr("MetadataPanel.download2")}</button></li>
            ))}</ul></div>
      )}{visibleTab === "run-details" && runDetails && (
        <div
          role="tabpanel"
          id={`${panelId}-panel-run-details`}
          aria-labelledby={`${panelId}-tab-run-details`}
        ><dl className="details-list">{runDetails.map((detailItem) => (
              <Fragment key={detailItem.label}><dt>{tv(detailItem.label)}</dt><dd>{tv(detailItem.value)}</dd></Fragment>
            ))}</dl></div>
      )}</CollapsiblePanel>
  );
}

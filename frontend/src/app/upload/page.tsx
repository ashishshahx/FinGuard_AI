import { PageHeader } from "@/components/shared/PageHeader";
import { UploadWorkspace } from "@/components/upload/UploadWorkspace";

export default function UploadDatasetPage() {
  return (
    <div className="space-y-5">
      <PageHeader
        title="Upload Data"
        description="Upload a payment CSV file to preview its rows, check required fields, and save it to your workspace."
        className="pb-4"
      />

      <UploadWorkspace />
    </div>
  );
}

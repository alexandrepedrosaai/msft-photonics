integration/azure/azure_ml.py
Azure Machine Learning integration layer for NLSE‑Lindblad unified pipeline.

Features:
- Workspace connection
- Dataset upload
- Experiment creation
- Command job submission
- Model registration
- Telemetry logging
- Local → cloud pipeline execution
import os
import json
import time
from typing import Dict, Any, Optional

from orchestration.pipeline import UnifiedPipeline

# Azure ML SDK
try:
    from azure.ai.ml import MLClient
    from azure.ai.ml.entities import (
        AmlCompute,
        Environment,
        CommandJob,
        Model,
        Data
    )
    from azure.identity import DefaultAzureCredential
    AZURE_AVAILABLE = True
except Exception:
    AZURE_AVAILABLE = False
    print("Azure ML SDK not available. Cloud integration disabled.")


# ============================================================
# Azure ML Workspace Wrapper
# ============================================================

class AzureMLWorkspace:
    """
    Wraps Azure ML workspace connection and resource management.
    """

    def __init__(self, subscription_id: str, resource_group: str, workspace_name: str):
        self.subscription_id = subscription_id
        self.resource_group = resource_group
        self.workspace_name = workspace_name

        self.client: Optional[MLClient] = None

        if AZURE_AVAILABLE:
            self._connect()

    # --------------------------------------------------------
    # Connect to workspace
    # --------------------------------------------------------

    def _connect(self):
        try:
            self.client = MLClient(
                DefaultAzureCredential(),
                subscription_id=self.subscription_id,
                resource_group_name=self.resource_group,
                workspace_name=self.workspace_name
            )
            print(f"Connected to Azure ML workspace: {self.workspace_name}")
        except Exception as e:
            print("Azure ML connection failed:", e)
            self.client = None

    # --------------------------------------------------------
    # Upload dataset
    # --------------------------------------------------------

    def upload_dataset(self, name: str, path: str) -> Optional[Data]:
        if not self.client:
            return None

        try:
            data = Data(
                name=name,
                path=path,
                type="uri_folder",
                description="NLSE‑Lindblad telemetry dataset"
            )
            self.client.data.create_or_update(data)
            print(f"Dataset uploaded: {name}")
            return data
        except Exception as e:
            print("Dataset upload failed:", e)
            return None

    # --------------------------------------------------------
    # Register model
    # --------------------------------------------------------

    def register_model(self, name: str, path: str) -> Optional[Model]:
        if not self.client:
            return None

        try:
            model = Model(
                name=name,
                path=path,
                type="custom_model",
                description="NLSE‑Lindblad trained Bonsai brain"
            )
            self.client.models.create_or_update(model)
            print(f"Model registered: {name}")
            return model
        except Exception as e:
            print("Model registration failed:", e)
            return None

    # --------------------------------------------------------
    # Submit command job
    # --------------------------------------------------------

    def submit_job(self, job: CommandJob):
        if not self.client:
            return None

        try:
            returned_job = self.client.jobs.create_or_update(job)
            print(f"Job submitted: {returned_job.name}")
            return returned_job
        except Exception as e:
            print("Job submission failed:", e)
            return None


# ============================================================
# Azure ML Pipeline Runner
# ============================================================

class AzureMLPipelineRunner:
    """
    Runs NLSE‑Lindblad pipeline locally and uploads results to Azure ML.
    """

    def __init__(self, workspace: AzureMLWorkspace):
        self.workspace = workspace

    # --------------------------------------------------------
    # Run local simulation
    # --------------------------------------------------------

    def run_local(self, steps=200) -> Dict[str, Any]:
        print("Running local NLSE‑Lindblad pipeline...")

        pipeline = UnifiedPipeline()
        pipeline.run(steps=steps)

        telemetry = pipeline.export_telemetry()

        # Save telemetry locally
        os.makedirs("telemetry", exist_ok=True)
        path = "telemetry/run.json"
        with open(path, "w") as f:
            json.dump(telemetry, f, indent=2)

        print("Local run complete. Telemetry saved.")

        return {"telemetry_path": path, "telemetry": telemetry}

    # --------------------------------------------------------
    # Upload telemetry to Azure ML
    # --------------------------------------------------------

    def upload_telemetry(self, telemetry_path: str):
        print("Uploading telemetry to Azure ML...")

        dataset = self.workspace.upload_dataset(
            name="nlse_lindblad_telemetry",
            path=os.path.dirname(telemetry_path)
        )

        return dataset

    # --------------------------------------------------------
    # Submit cloud job
    # --------------------------------------------------------

    def submit_cloud_job(self, script_path: str, compute_name="cpu-cluster"):
        if not self.workspace.client:
            print("Azure ML not available.")
            return None

        print("Submitting cloud job...")

        job = CommandJob(
            code="./",
            command=f"python {script_path}",
            environment=Environment(
                name="nlse-env",
                conda_file="environment.yml",
                description="NLSE‑Lindblad environment"
            ),
            compute=compute_name,
            display_name="nlse_lindblad_cloud_run"
        )

        return self.workspace.submit_job(job)

    # --------------------------------------------------------
    # Full cloud pipeline
    # --------------------------------------------------------

    def run_cloud_pipeline(self, local_steps=200, script_path="scripts/cloud_run.py"):
        """
        Full workflow:
        - Run local simulation
        - Upload telemetry
        - Submit cloud job
        """
        result = self.run_local(local_steps)
        dataset = self.upload_telemetry(result["telemetry_path"])
        job = self.submit_cloud_job(script_path)

        return {
            "local_result": result,
            "dataset": dataset,
            "job": job
        }


# ============================================================
# Standalone test
# ============================================================

def main():
    if not AZURE_AVAILABLE:
        print("Azure ML SDK not available. Exiting.")
        return

    workspace = AzureMLWorkspace(
        subscription_id="YOUR_SUBSCRIPTION_ID",
        resource_group="YOUR_RESOURCE_GROUP",
        workspace_name="YOUR_WORKSPACE_NAME"
    )

    runner = AzureMLPipelineRunner(workspace)

    result = runner.run_cloud_pipeline(
        local_steps=100,
        script_path="scripts/cloud_run.py"
    )

    print("Cloud pipeline executed.")
    print("Result keys:", list(result.keys()))


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    main()

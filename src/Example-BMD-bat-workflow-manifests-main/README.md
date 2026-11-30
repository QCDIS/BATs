# Workflow manifests for the Biodiversity Analysis Tools (BATs)

>⚠️ The exit handler for each of the workflows is currently implemented in the argo-connector logic, the implementation can be seen here: https://github.com/Senckenberg-DCBiodivIT/FAIR-workflow-platform-argo-connector/blob/add-exit-handler/app/exit-handler-template.yaml and we need to decide whether we want to keep it there or move it to the workflow manifests.

We use argo as a workflow engine in BMD. This repository contains the workflow manifests for the Biodiversity Analysis Tools (BATs) that are used in BMD. Argo Workflows uses `yaml` files for defining workflows, which allows for the orchestration of complex data processing pipelines.

To view the workflow configuration fields avaiable in Argo Workflows, please refer to: [https://argo-workflows.readthedocs.io/en/latest/fields/](https://argo-workflows.readthedocs.io/en/latest/fields/).

The templates are organized into individual directions per workflow. The directories contain a `workflow.yaml` template file and a `ro-crate-metadata.json` file that describes the workflow and its inputs/outputs. The `workflow.yaml` file defines the steps of the workflow, while the `ro-crate-metadata.json` file provides metadata about the workflow, such as its name, description, datasets, and version.


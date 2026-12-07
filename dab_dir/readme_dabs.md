# Databricks Asset Bundles (DAB) YAML Cheatsheet

## Top-level structure of `databricks.yml`

```yaml
bundle:
  name: my_project                    # required
  databricks_cli_version: ">=0.250.0" # optional version pin

include:                              # pull in other YAML files
  - resources/*.yml

variables: {}                         # parameterize the bundle
workspace: {}                         # host, root_path, profile
artifacts: {}                         # build steps (wheels, etc.)
resources: {}                         # jobs, pipelines, etc.
targets: {}                           # dev / staging / prod overrides
permissions: []                       # bundle-wide ACLs
run_as: {}                            # identity for runs
sync: {}                              # which local files to upload
presets: {}                           # naming prefix, tags, pause schedules
```

## Variables and substitutions

```yaml
variables:
  catalog:
    description: Unity Catalog name
    default: dev_catalog
  warehouse_id:
    lookup:
      warehouse: "Shared Warehouse"   # resolve by name at deploy time
  cluster_cfg:
    type: complex                     # object/list variable
    default:
      spark_version: 15.4.x-scala2.12
      node_type_id: i3.xlarge
      num_workers: 2
```

| Substitution | Meaning |
|---|---|
| `${var.catalog}` | Variable value |
| `${bundle.target}` | Current target name |
| `${bundle.name}` | Bundle name |
| `${workspace.file_path}` | Deployed files location |
| `${workspace.current_user.userName}` | Deploying user |
| `${resources.jobs.my_job.id}` | Reference another resource |
| `${var.cluster_cfg}` | Inject a complex variable |

Override variables from the CLI with `--var="catalog=prod"` or the env var `BUNDLE_VAR_catalog=prod`.

## Targets

```yaml
targets:
  dev:
    mode: development                 # prefixes names, pauses schedules
    default: true
    workspace:
      host: https://dev.cloud.databricks.com
    variables:
      catalog: dev_catalog

  prod:
    mode: production                  # requires explicit root_path/run_as/permissions
    workspace:
      host: https://prod.cloud.databricks.com
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    run_as:
      service_principal_name: "<app-id>"
    permissions:
      - group_name: data-engineers
        level: CAN_MANAGE
      - group_name: analysts
        level: CAN_VIEW
    variables:
      catalog: prod_catalog
```

Targets deep-merge into the top-level config. Lists of tasks are merged by `task_key`, and clusters by `job_cluster_key`. Add `resources:` inside a target to override a single resource.

## Resources

### Job

```yaml
resources:
  jobs:
    etl_job:
      name: etl-${bundle.target}
      schedule:
        quartz_cron_expression: "0 0 6 * * ?"
        timezone_id: America/New_York
        pause_status: UNPAUSED
      parameters:
        - name: catalog
          default: ${var.catalog}
      email_notifications:
        on_failure: [me@example.com]
      max_concurrent_runs: 1
      tasks:
        - task_key: ingest
          notebook_task:
            notebook_path: ../src/ingest.py
            base_parameters:
              env: ${bundle.target}
          job_cluster_key: main
        - task_key: transform
          depends_on:
            - task_key: ingest
          python_wheel_task:
            package_name: my_pkg
            entry_point: main
          libraries:
            - whl: ../dist/*.whl
          environment_key: default      # serverless
        - task_key: sql_step
          sql_task:
            warehouse_id: ${var.warehouse_id}
            file:
              path: ../src/query.sql
        - task_key: run_pipeline
          pipeline_task:
            pipeline_id: ${resources.pipelines.dlt.id}
      job_clusters:
        - job_cluster_key: main
          new_cluster: ${var.cluster_cfg}
      environments:                     # serverless env
        - environment_key: default
          spec:
            client: "2"
            dependencies: [pandas]
```

Other task types: `spark_python_task`, `spark_jar_task`, `dbt_task`, `run_job_task`, `condition_task`, `for_each_task`.

### Pipeline (Lakeflow Declarative Pipelines / DLT)

```yaml
resources:
  pipelines:
    dlt:
      name: dlt-${bundle.target}
      catalog: ${var.catalog}
      schema: bronze
      serverless: true
      continuous: false
      development: true
      libraries:
        - notebook:
            path: ../src/dlt_pipeline.py
        - file:
            path: ../src/transforms.sql
      configuration:
        env: ${bundle.target}
```

### Other common resources

```yaml
resources:
  experiments:
    exp: { name: /Users/${workspace.current_user.userName}/exp }
  models:
    m: { name: my_model }
  registered_models:                    # Unity Catalog models
    rm: { name: my_model, catalog_name: main, schema_name: ml }
  schemas:
    s: { name: analytics, catalog_name: ${var.catalog} }
  volumes:
    v: { name: raw, catalog_name: ${var.catalog}, schema_name: bronze }
  clusters:
    c: { cluster_name: shared, spark_version: 15.4.x-scala2.12, node_type_id: i3.xlarge, num_workers: 1 }
  model_serving_endpoints: {}
  quality_monitors: {}
  dashboards: {}
  apps: {}
```

Check the schema for your CLI version, since the available resource types keep growing.

## Artifacts, sync, presets

```yaml
artifacts:
  my_wheel:
    type: whl
    build: python -m build --wheel
    path: .

sync:
  include: [src/**]
  exclude: [tests/**, "*.pyc"]
  paths: [../shared_lib]                # sync files outside the bundle root

presets:
  name_prefix: "[${workspace.current_user.short_name}] "
  pipelines_development: true
  trigger_pause_status: PAUSED
  tags:
    team: data-eng
```

## Permission levels

- **Jobs:** `CAN_VIEW`, `CAN_MANAGE_RUN`, `CAN_MANAGE`, `IS_OWNER`
- **Pipelines:** `CAN_VIEW`, `CAN_RUN`, `CAN_MANAGE`, `IS_OWNER`
- **Principals:** `user_name`, `group_name`, `service_principal_name`

## CLI commands

```bash
databricks bundle init                         # scaffold from template
databricks bundle validate -t dev              # check config
databricks bundle deploy -t dev                # deploy to target
databricks bundle run etl_job -t dev           # run a job/pipeline
databricks bundle run etl_job --params a=1     # with job params
databricks bundle summary -t dev               # show deployed resources and URLs
databricks bundle generate job --existing-job-id 123   # export existing job to YAML
databricks bundle deployment bind <key> <id>   # attach an existing resource
databricks bundle destroy -t dev --auto-approve
databricks bundle schema                       # print JSON schema (for IDE autocomplete)
```

## Tips

- **Paths** in resource files are relative to the YAML file that contains them, not the bundle root.
- **Production mode** enforces `root_path`, forbids user-specific paths, and requires `run_as` or `permissions` checks.
- **State** is stored in `${workspace.root_path}/state`. Renaming a resource key creates a new resource rather than renaming the old one.
- **IDE support:** run `databricks bundle schema > bundle_config_schema.json` and point the VS Code YAML extension at it.
- **Debugging:** use `databricks bundle validate -o json` to see the fully resolved config after merges and substitutions.

> Written from memory of the current CLI. Check the [DAB reference docs](https://docs.databricks.com/aws/en/dev-tools/bundles/settings) for newer resource types or fields.

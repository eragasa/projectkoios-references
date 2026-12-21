export const WORKSPACE_PACKAGES = Object.freeze([
  {
    distribution: "projectkoios-references",
    namespace: "projectkoios.references",
    sourceRoot: "src/python/projectkoios/references",
  },
  {
    distribution: "projectkoios-ingestion",
    namespace: "projectkoios.ingestion",
    sourceRoot: "packages/ingestion/src/python/projectkoios/ingestion",
  },
  {
    distribution: "projectkoios-search",
    namespace: "projectkoios.search",
    sourceRoot: "packages/search/src/python/projectkoios/search",
  },
  {
    distribution: "projectkoios-rendering",
    namespace: "projectkoios.rendering",
    sourceRoot: "packages/rendering/src/python/projectkoios/rendering",
  },
  {
    distribution: "projectkoios-integration-pybtex",
    namespace: "projectkoios.integration.pybtex",
    sourceRoot:
      "packages/projectkoios-integration-pybtex/python/src/projectkoios/integration/pybtex",
  },
] as const);

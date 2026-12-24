module.exports = {
  forbidden: [
    {
      name: "no-circular-dependencies",
      severity: "error",
      from: {},
      to: { circular: true },
    },
    {
      name: "reusable-library-does-not-import-the-app",
      severity: "error",
      from: { path: "^src/" },
      to: { path: "^apps/reference-console/" },
    },
    {
      name: "browser-code-does-not-import-the-pi-server",
      severity: "error",
      from: { path: "^(src|apps/reference-console/src)/" },
      to: { path: "^server/" },
    },
    {
      name: "pi-server-does-not-import-browser-features",
      severity: "error",
      from: { path: "^server/" },
      to: { path: "^apps/reference-console/src/" },
    },
    {
      name: "browser-code-does-not-import-the-pi-sdk",
      severity: "error",
      from: { path: "^(src|apps/reference-console/src)/" },
      to: { path: "node_modules/@earendil-works/pi-coding-agent" },
    },
    {
      name: "tests-do-not-become-runtime-dependencies",
      severity: "error",
      from: { path: "^(src|apps/reference-console/src)/" },
      to: { path: "(^|/)tests?/" },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    tsConfig: { fileName: "tsconfig.json" },
    enhancedResolveOptions: {
      exportsFields: ["exports"],
      conditionNames: ["types", "import", "default"],
    },
  },
};

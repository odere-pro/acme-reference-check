declare module "virtual:odere_ds/workbench" {
  const settings: Required<import("./integration.ts").Options> & {
    srcDir: string;
  };
  export default settings;
}

declare module "virtual:odere_ds/panel" {
  const url: string;
  export default url;
}

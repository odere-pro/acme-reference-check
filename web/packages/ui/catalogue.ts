import Badge from "./components/Badge/Badge.astro";
import { fixtures as badgeFixtures } from "./components/Badge/Badge.fixtures.ts";
import BarChart from "./components/BarChart/BarChart.astro";
import { fixtures as barChartFixtures } from "./components/BarChart/BarChart.fixtures.ts";
import BulletChart from "./components/BulletChart/BulletChart.astro";
import { fixtures as bulletChartFixtures } from "./components/BulletChart/BulletChart.fixtures.ts";
import Button from "./components/Button/Button.astro";
import { fixtures as buttonFixtures } from "./components/Button/Button.fixtures.ts";
import CopyButton from "./components/CopyButton/CopyButton.astro";
import { fixtures as copyButtonFixtures } from "./components/CopyButton/CopyButton.fixtures.ts";
import DataTable from "./components/DataTable/DataTable.astro";
import { fixtures as dataTableFixtures } from "./components/DataTable/DataTable.fixtures.ts";
import DocLayout from "./layouts/DocLayout/DocLayout.astro";
import { fixtures as docLayoutFixtures } from "./layouts/DocLayout/DocLayout.fixtures.ts";
import Figure from "./components/Figure/Figure.astro";
import { fixtures as figureFixtures } from "./components/Figure/Figure.fixtures.ts";
import FilterBar from "./components/FilterBar/FilterBar.astro";
import { fixtures as filterBarFixtures } from "./components/FilterBar/FilterBar.fixtures.ts";
import Frame from "./layouts/Frame/Frame.astro";
import { fixtures as frameFixtures } from "./layouts/Frame/Frame.fixtures.ts";
import Kicker from "./components/Kicker/Kicker.astro";
import { fixtures as kickerFixtures } from "./components/Kicker/Kicker.fixtures.ts";
import Lead from "./components/Lead/Lead.astro";
import { fixtures as leadFixtures } from "./components/Lead/Lead.fixtures.ts";
import Legend from "./components/Legend/Legend.astro";
import { fixtures as legendFixtures } from "./components/Legend/Legend.fixtures.ts";
import Link from "./components/Link/Link.astro";
import { fixtures as linkFixtures } from "./components/Link/Link.fixtures.ts";
import ModeSwitch from "./components/ModeSwitch/ModeSwitch.astro";
import { fixtures as modeSwitchFixtures } from "./components/ModeSwitch/ModeSwitch.fixtures.ts";
import Part from "./layouts/Part/Part.astro";
import { fixtures as partFixtures } from "./layouts/Part/Part.fixtures.ts";
import PartNav from "./components/PartNav/PartNav.astro";
import { fixtures as partNavFixtures } from "./components/PartNav/PartNav.fixtures.ts";
import ProgressBar from "./components/ProgressBar/ProgressBar.astro";
import { fixtures as progressBarFixtures } from "./components/ProgressBar/ProgressBar.fixtures.ts";
import Section from "./layouts/Section/Section.astro";
import { fixtures as sectionFixtures } from "./layouts/Section/Section.fixtures.ts";
import StatTiles from "./components/StatTiles/StatTiles.astro";
import { fixtures as statTilesFixtures } from "./components/StatTiles/StatTiles.fixtures.ts";
import Table from "./components/Table/Table.astro";
import { fixtures as tableFixtures } from "./components/Table/Table.fixtures.ts";
import Toc from "./components/Toc/Toc.astro";
import { fixtures as tocFixtures } from "./components/Toc/Toc.fixtures.ts";
import VisuallyHidden from "./components/VisuallyHidden/VisuallyHidden.astro";
import { fixtures as visuallyHiddenFixtures } from "./components/VisuallyHidden/VisuallyHidden.fixtures.ts";

export type Entry = {
  name: string;
  component: (props: never) => unknown;
  fixtures: Record<string, object>;
  page?: boolean;
  sample?: string;
};

export const catalogue: Entry[] = [
  { name: "Badge", component: Badge, fixtures: badgeFixtures },
  { name: "BarChart", component: BarChart, fixtures: barChartFixtures },
  {
    name: "BulletChart",
    component: BulletChart,
    fixtures: bulletChartFixtures,
  },
  { name: "Button", component: Button, fixtures: buttonFixtures },
  {
    name: "CopyButton",
    component: CopyButton,
    fixtures: copyButtonFixtures,
    sample: "npm run build",
  },
  { name: "DataTable", component: DataTable, fixtures: dataTableFixtures },
  {
    name: "DocLayout",
    component: DocLayout,
    fixtures: docLayoutFixtures,
    page: true,
  },
  { name: "Figure", component: Figure, fixtures: figureFixtures },
  { name: "FilterBar", component: FilterBar, fixtures: filterBarFixtures },
  { name: "Frame", component: Frame, fixtures: frameFixtures, page: true },
  { name: "Kicker", component: Kicker, fixtures: kickerFixtures },
  { name: "Lead", component: Lead, fixtures: leadFixtures },
  { name: "Legend", component: Legend, fixtures: legendFixtures },
  { name: "Link", component: Link, fixtures: linkFixtures },
  { name: "ModeSwitch", component: ModeSwitch, fixtures: modeSwitchFixtures },
  { name: "Part", component: Part, fixtures: partFixtures },
  { name: "PartNav", component: PartNav, fixtures: partNavFixtures },
  {
    name: "ProgressBar",
    component: ProgressBar,
    fixtures: progressBarFixtures,
  },
  { name: "Section", component: Section, fixtures: sectionFixtures },
  { name: "StatTiles", component: StatTiles, fixtures: statTilesFixtures },
  { name: "Table", component: Table, fixtures: tableFixtures },
  { name: "Toc", component: Toc, fixtures: tocFixtures },
  {
    name: "VisuallyHidden",
    component: VisuallyHidden,
    fixtures: visuallyHiddenFixtures,
  },
];

export type StartCard = {
  role: string;
  text: string;
  links: { label: string; id: string }[];
};

export const START: StartCard[] = [
  {
    role: "General practitioner",
    text: "What the check shows, and what it does not do.",
    links: [
      { label: "The idea", id: "the-idea" },
      { label: "Questions of a GP", id: "general-practitioner-gp" },
    ],
  },
  {
    role: "AI engineer",
    text: "How code checks the model, and the results.",
    links: [
      { label: "Data flow", id: "data-flow" },
      { label: "Eval metrics", id: "each-eval-metric" },
      { label: "API reference", id: "api-reference" },
    ],
  },
  {
    role: "Tech lead",
    text: "The key decision, and how to run the check.",
    links: [
      { label: "The key decision", id: "the-key-decision" },
      { label: "Install and run", id: "install" },
      { label: "API reference", id: "api-reference" },
    ],
  },
];

import ts from "typescript";
import type { Prop } from "./props.ts";

const membersOf = (file: ts.SourceFile) => {
  const alias = file.statements
    .filter(ts.isTypeAliasDeclaration)
    .find((node) => node.name.text === "Props");
  return alias && ts.isTypeLiteralNode(alias.type) ? alias.type.members : [];
};

export const readProps = (text: string): Prop[] => {
  const file = ts.createSourceFile("Props.ts", text, ts.ScriptTarget.Latest);
  return membersOf(file).flatMap((member) =>
    ts.isPropertySignature(member)
      ? [
          {
            name: member.name.getText(file),
            type: member.type?.getText(file).replace(/\s+/g, " ") ?? "unknown",
            optional: member.questionToken !== undefined,
          },
        ]
      : [],
  );
};

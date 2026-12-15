import ts from "typescript";

export type Prop = { name: string; type: string; optional: boolean };

const membersOf = (file: ts.SourceFile) => {
  const alias = file.statements
    .filter(ts.isTypeAliasDeclaration)
    .find((node) => node.name.text === "Props");
  return alias && ts.isTypeLiteralNode(alias.type) ? alias.type.members : [];
};

const oneLine = (text: string) => text.replace(/\s+/g, " ").replace(/^\| /, "");

export const readProps = (text: string): Prop[] => {
  const file = ts.createSourceFile("Props.ts", text, ts.ScriptTarget.Latest);
  return membersOf(file).flatMap((member) =>
    ts.isPropertySignature(member)
      ? [
          {
            name:
              ts.isIdentifier(member.name) || ts.isStringLiteral(member.name)
                ? member.name.text
                : member.name.getText(file),
            type: oneLine(member.type?.getText(file) ?? "unknown"),
            optional: member.questionToken !== undefined,
          },
        ]
      : [],
  );
};

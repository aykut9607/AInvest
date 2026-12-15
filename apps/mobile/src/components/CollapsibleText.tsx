import { useEffect, useState } from "react";
import { StyleSheet, Text, View, type StyleProp, type TextStyle } from "react-native";
import { useLanguage } from "../i18n";
import { spacing } from "../theme";
import TextButton from "./TextButton";

interface Props {
  text: string;
  style?: StyleProp<TextStyle>;
}

// advisor, 12 Dec: a Coach explanation shows only its first paragraph until the user opens the rest (the web app's
// AiAnswer collapsible does the same). A new text closes it again.
export default function CollapsibleText({ text, style }: Props) {
  const { t } = useLanguage();
  const [expanded, setExpanded] = useState(false);
  const paragraphs = text.split(/\n+/).map((part) => part.trim()).filter(Boolean);

  useEffect(() => setExpanded(false), [text]);

  return (
    <View>
      <Text style={style}>{paragraphs[0] ?? ""}</Text>
      {expanded
        ? paragraphs.slice(1).map((paragraph, index) => (
            <Text key={index} style={[style, styles.paragraph]}>
              {paragraph}
            </Text>
          ))
        : null}
      {paragraphs.length > 1 ? (
        <TextButton title={expanded ? t.showLess : t.readMore(paragraphs.length - 1)} onPress={() => setExpanded(!expanded)} />
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  paragraph: { marginTop: spacing.sm },
});

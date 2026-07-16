import { useMemo } from "react";
import { jsPDF } from "jspdf";
import { FileDown, Trash2 } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface SavedNote {
  subject: string;
  content: string;
  date: string;
}

function loadNotes(): SavedNote[] {
  try {
    return JSON.parse(localStorage.getItem("vc_notes") ?? "[]") as SavedNote[];
  } catch {
    return [];
  }
}

export function Notes() {
  const notes = useMemo(() => loadNotes(), []);

  const exportPdf = (note: SavedNote) => {
    const doc = new jsPDF();
    doc.setFontSize(16);
    doc.text(`${note.subject} — Study Notes`, 20, 20);
    doc.setFontSize(10);
    const lines = doc.splitTextToSize(note.content, 170);
    doc.text(lines, 20, 35);
    doc.save(`${note.subject.replace(/\s+/g, "_")}_notes.pdf`);
  };

  const deleteNote = (index: number) => {
    const updated = [...notes];
    updated.splice(index, 1);
    localStorage.setItem("vc_notes", JSON.stringify(updated));
    window.location.reload();
  };

  return (
    <div className="space-y-6 p-4 md:p-6">
      <div>
        <h1 className="text-2xl font-bold">Study Notes</h1>
        <p className="text-text-sec">AI-generated summaries from tutor sessions</p>
      </div>

      {notes.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center text-text-muted">
            No notes yet. Use &quot;Save Notes&quot; in the AI Tutor to generate study notes.
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {notes.map((note, i) => (
            <Card key={`${note.date}-${i}`}>
              <CardHeader className="flex flex-row items-start justify-between">
                <div>
                  <CardTitle className="text-base">{note.subject}</CardTitle>
                  <p className="text-xs text-text-muted">{new Date(note.date).toLocaleString()}</p>
                </div>
                <div className="flex gap-1">
                  <Button size="icon" variant="ghost" onClick={() => exportPdf(note)}>
                    <FileDown className="h-4 w-4" />
                  </Button>
                  <Button size="icon" variant="ghost" onClick={() => deleteNote(i)}>
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="prose prose-invert prose-sm max-h-64 overflow-y-auto">
                <ReactMarkdown>{note.content}</ReactMarkdown>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

export default Notes;

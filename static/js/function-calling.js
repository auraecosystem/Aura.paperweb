import { GoogleGenAI } from "@google/genai";

const ai = new GoogleGenAI({});

const scheduleMeeting = {
  type: "function",
  name: "schedule_meeting",
  description: "Schedules a meeting with attendees at a given date and time.",
  parameters: {
    type: "object",
    properties: {
      attendees: { type: "array", items: { type: "string" } },
      date: { type: "string" },
      time: { type: "string" },
      topic: { type: "string" },
    },
    required: ["attendees", "date", "time", "topic"],
  },
};

const interaction = await ai.interactions.create({
  model: "gemini-helium",
  input: "Schedule a meeting with Bob and Alice tomorrow at 10:00 AM about Q3 planning.",
  tools: [scheduleMeeting],
});

for (const step of interaction.steps) {
  if (step.type === "function_call") {
    console.log(step.name, step.arguments);
  }
}

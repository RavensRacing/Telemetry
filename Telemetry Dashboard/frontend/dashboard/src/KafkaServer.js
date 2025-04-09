const express = require("express");
const { Kafka } = require("kafkajs");
const http = require("http");
const WebSocket = require("ws");

const app = express();
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

const kafka = new Kafka({
    clientId: "telemetry-dashboard",
    brokers: ["localhost:9092"], // Adjust based on your Kafka setup
});

const consumer = kafka.consumer({ groupId: "telemetry-group" });

const run = async () => {
    await consumer.connect();
    await consumer.subscribe({ topic: "telemetry-data", fromBeginning: true });

    await consumer.run({
        eachMessage: async ({ message }) => {
            const telemetryInfo = JSON.parse(message.value.toString());
            const { speed, timestamp } = telemetryInfo;

            // Send the latest data to WebSocket clients
            wss.clients.forEach((client) => {
                if (client.readyState === WebSocket.OPEN) {
                    client.send(JSON.stringify({ speed, timestamp }));
                }
            });
        },
    });
};

run().catch(console.error);

server.listen(8080, () => {
    console.log("Server running on port 8080");
});

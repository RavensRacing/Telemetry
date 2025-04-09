/*import React, { createContext, useState, useEffect } from "react";
import useWebSocket from "react-use-websocket";

export const TelemetryContext = createContext(null);

export const TelemetryProvider = ({ children }) => {
  const [latestData, setLatestData] = useState(null);

  // Connect to WebSocket
  const { lastMessage } = useWebSocket("ws://127.0.0.1:8000/ws/telemetry", {
    shouldReconnect: () => true, // Auto-reconnect on disconnect
  });

  useEffect(() => {
    if (lastMessage !== null) {
      const newData = JSON.parse(lastMessage.data);
      if (newData.length > 0) {
        setLatestData(newData[newData.length - 1]); // Store the latest record
      }
    }
  }, [lastMessage]);

  return (
    <TelemetryContext.Provider value={{ latestData }}>
      {children}
    </TelemetryContext.Provider>
  );
};
*/

import React, { createContext, useState, useEffect } from "react";

export const TelemetryContext = createContext();

export const KafkaProvider = ({ children }) => {
    const [latestData, setLatestData] = useState([]);

    useEffect(() => {
        const ws = new WebSocket("ws://localhost:8080");

        ws.onmessage = (event) => {
            const newData = JSON.parse(event.data);
            setLatestData((prevData) => [...prevData.slice(-49), newData]); // Store last 50 points
        };

        return () => ws.close(); // Cleanup WebSocket on unmount
    }, []);

    return (
        <TelemetryContext.Provider value={latestData}>
            {children}
        </TelemetryContext.Provider>
    );
};


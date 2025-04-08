import React from 'react';
import './App.css';
import ThrottleSpeedChart from './ThrottleSpeed';
import TractionCircle from './TractionCircle';
import { TelemetryDataProvider } from './DataProvider';
import { KafkaProvider } from './WebsocketProvider';
import RacingLine from './RacingLine';

function App() {

  return (
        <div className="App">
          <KafkaProvider>
            <h1>Throttle/Speed/BrakePress</h1>
            <ThrottleSpeedChart />

          </KafkaProvider>
    </div>
  );
}

export default App;

import Header from "../components/Common/Header";
import ChatWindow from "../components/Chat/ChatWindow";

function Home() {
  return (
    <div className="app">
      <Header />

      <main className="main-content">
        <ChatWindow />
      </main>
    </div>
  );
}

export default Home;
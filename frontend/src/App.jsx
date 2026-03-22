import { useEffect, useState } from "react"
import ForceGraph2D from "react-force-graph-2d"

export default function App() {
  const [graphData, setGraphData] = useState({ nodes: [], links: [] })

  useEffect(() => {
    fetch("http://localhost:8000/graph")
      .then(res => res.json())
      .then(data => {
        // react-force-graph uses "links" not "edges"
        setGraphData({
          nodes: data.nodes,
          links: data.edges
        })
      })
  }, [])

  return (
    <div style={{ background: "#0f0f0f", height: "100vh", width: "100vw" }}>
      <h2 style={{ color: "white", position: "absolute", padding: "16px", margin: 0 }}>
        📚 BookMind
      </h2>
      <ForceGraph2D
        graphData={graphData}
        nodeLabel="label"
        nodeColor={node => node.type === "book" ? "#7c3aed" : "#0ea5e9"}
        nodeRelSize={6}
        linkColor={() => "#ffffff22"}
        backgroundColor="#0f0f0f"
        nodeCanvasObject={(node, ctx, globalScale) => {
          const label = node.label
          const fontSize = node.type === "book" ? 14 / globalScale : 11 / globalScale
          ctx.font = `${fontSize}px Sans-Serif`
          ctx.fillStyle = node.type === "book" ? "#a78bfa" : "#38bdf8"
          ctx.beginPath()
          ctx.arc(node.x, node.y, node.type === "book" ? 8 : 4, 0, 2 * Math.PI)
          ctx.fill()
          ctx.fillStyle = "white"
          ctx.textAlign = "center"
          ctx.fillText(label, node.x, node.y + (node.type === "book" ? 16 : 12))
        }}
      />
    </div>
  )
}

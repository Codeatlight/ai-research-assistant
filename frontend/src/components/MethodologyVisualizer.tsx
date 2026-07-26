import React, { useState, useEffect } from 'react';
import { ReactFlow, Controls, Background, ReactFlowProvider } from '@xyflow/react';
import type { Node, Edge } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import axios from 'axios';
import { API_BASE_URL } from '../config';
import { Loader2, Download } from 'lucide-react';
import { toJpeg } from 'html-to-image';

const nodeStyle = {
  background: '#c4b5fd',
  color: '#000',
  border: '2px solid #000',
  borderRadius: '12px',
  padding: '12px 16px',
  fontWeight: 'bold',
  width: '300px',
  textAlign: 'center' as const,
  boxShadow: '4px 4px 0px 0px rgba(0,0,0,1)',
  fontFamily: '"Quicksand", sans-serif'
};

const MethodologyVisualizer: React.FC<{ paperId: string }> = ({ paperId }) => {
  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMethodology = async () => {
      try {
        const res = await axios.get(`${API_BASE_URL}/api/paper/${paperId}/methodology`);
        const steps: {label: string, description: string}[] = res.data.steps;
        
        const newNodes: Node[] = steps.map((step, index) => ({
          id: `${index + 1}`,
          position: { x: 250, y: index * 180 },
          data: { label: (
            <div>
              <div style={{ fontSize: '16px', marginBottom: '8px' }}>{step.label}</div>
              <div style={{ fontSize: '12px', fontWeight: 'normal', color: '#4b5563' }}>{step.description}</div>
            </div>
          )},
          type: index === 0 ? 'input' : (index === steps.length - 1 ? 'output' : 'default'),
          style: nodeStyle
        }));
        
        const newEdges: Edge[] = steps.slice(0, -1).map((_, index) => ({
          id: `e${index + 1}-${index + 2}`,
          source: `${index + 1}`,
          target: `${index + 2}`,
          animated: true,
          style: { stroke: '#6366f1', strokeWidth: 2 }
        }));

        setNodes(newNodes);
        setEdges(newEdges);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    
    if (paperId) {
        fetchMethodology();
    }
  }, [paperId]);

  return (
    <div className="h-full w-full bg-neo-blue rounded-3xl neo-shadow-sm neo-border p-8 flex flex-col">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-3xl font-black text-theme-text flex items-center gap-4">
            <div className="bg-theme-card p-2 rounded-full neo-border">
                <Loader2 className="w-8 h-8 opacity-0 hidden" />
            </div>
            Methodology Extraction
        </h3>
        {!loading && nodes.length > 0 && (
          <button 
            onClick={() => {
              const node = document.querySelector('.react-flow') as HTMLElement;
              if (node) {
                toJpeg(node, { backgroundColor: '#ffffff', quality: 0.95, fontEmbedCSS: '' }).then(dataUrl => {
                  const a = document.createElement('a');
                  a.href = dataUrl;
                  a.download = 'methodology.jpg';
                  a.click();
                });
              }
            }}
            className="flex items-center gap-2 bg-neo-yellow px-4 py-2 rounded-full neo-border font-bold hover:-translate-y-1 transition-all"
          >
            <Download size={20} /> Download JPG
          </button>
        )}
      </div>
      <div className="flex-1 neo-border rounded-2xl bg-theme-card relative overflow-hidden flex flex-col">
        {loading ? (
           <div className="flex flex-col items-center justify-center h-full text-theme-muted space-y-4">
               <Loader2 className="w-10 h-10 animate-spin text-theme-text" />
               <p>Extracting methodology from paper...</p>
           </div>
        ) : (
           <ReactFlowProvider>
               <div className="absolute bottom-4 left-4 z-50">
                  <Controls />
               </div>
               <div className="flex-1 overflow-y-auto relative w-full h-full">
                   <div style={{ height: `${Math.max(600, nodes.length * 180 + 200)}px` }} className="w-full">
                       <ReactFlow 
                         nodes={nodes} 
                         edges={edges} 
                         panOnScroll={true}
                         zoomOnScroll={true}
                         panOnDrag={true}
                         preventScrolling={false}
                         nodesDraggable={false}
                       >
                         <Background color="#ccc" gap={20} />
                       </ReactFlow>
                   </div>
               </div>
           </ReactFlowProvider>
        )}
      </div>
    </div>
  );
};

export default MethodologyVisualizer;

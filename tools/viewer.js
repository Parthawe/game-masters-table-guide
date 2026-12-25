import {
  AmbientLight, Color, DirectionalLight, Mesh, MeshBasicMaterial, PerspectiveCamera,
  RingGeometry, Scene, WebGLRenderer
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const areas = {
  drop: [-1.77,.92],
  join: [1.65,.88],
  host: [1.49,-1.50]
};

export async function mount(canvas) {
  const renderer = new WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
  try {
    const scene = new Scene();
    scene.background = new Color('#102e27');
    const camera = new PerspectiveCamera(37,1,.1,60);
    const lamp = new DirectionalLight('#fff1d2',3);
    lamp.position.set(0,6,4);
    scene.add(lamp,new AmbientLight('#c7ddff',1.9));
    const { scene: table } = await new GLTFLoader().loadAsync(new URL('./table.glb',import.meta.url).href);
    scene.add(table);
    const outline = new Mesh(new RingGeometry(1.27,1.35,56),new MeshBasicMaterial({color:'#ffcd68'}));
    outline.rotation.x = -Math.PI/2;
    scene.add(outline);
    let state = 'drop';

    function draw() {
      if (canvas.hidden) return;
      const { clientWidth,clientHeight } = canvas;
      if (!clientWidth || !clientHeight) return;
      renderer.setSize(clientWidth,clientHeight,false);
      camera.aspect = clientWidth/clientHeight;
      camera.updateProjectionMatrix();
      const [x,z] = areas[state];
      camera.position.set(1.15+x*.24,9.6,4.15+z*.4);
      camera.lookAt(x*.32,.13,z*.32);
      outline.position.set(x,.091,z);
      renderer.render(scene,camera);
    }
    new ResizeObserver(draw).observe(canvas);
    return next => { state=next; draw(); };
  } catch (error) {
    renderer.dispose();
    throw error;
  }
}

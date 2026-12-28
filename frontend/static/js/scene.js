
import * as THREE from "three";

const container = document.getElementById("scene-container");

if (container) {
    try {
        const scene = new THREE.Scene();
        scene.background = new THREE.Color("#050910");
        scene.fog = new THREE.FogExp2("#050910", 0.028);

        const camera = new THREE.PerspectiveCamera(
            42,
            container.clientWidth / container.clientHeight,
            0.1,
            100
        );

        camera.position.set(9, 7, 17);
        camera.lookAt(0, 2, -1);

        const renderer = new THREE.WebGLRenderer({
            antialias: true,
            alpha: true,
            powerPreference: "high-performance"
        });

        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.8));
        renderer.setSize(container.clientWidth, container.clientHeight);
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.4;

        container.appendChild(renderer.domElement);

        // Lighting
        scene.add(new THREE.AmbientLight("#b0cce0", 0.95));

        const cyanLight = new THREE.PointLight("#35d9df", 105, 32);
        cyanLight.position.set(4, 7, 3);
        scene.add(cyanLight);

        const blueLight = new THREE.PointLight("#386dff", 110, 36);
        blueLight.position.set(-7, 5, -4);
        scene.add(blueLight);

        const frontLight = new THREE.PointLight("#8abaff", 65, 24);
        frontLight.position.set(0, 5, 9);
        scene.add(frontLight);

        const overhead = new THREE.DirectionalLight("#d6eaff", 1.8);
        overhead.position.set(2, 12, 5);
        scene.add(overhead);

        // Materials
        const shellMaterial = new THREE.MeshStandardMaterial({
            color: "#263b4e",
            metalness: 0.72,
            roughness: 0.32
        });

        const innerMaterial = new THREE.MeshStandardMaterial({
            color: "#0b1420",
            metalness: 0.45,
            roughness: 0.48
        });

        const metalMaterial = new THREE.MeshStandardMaterial({
            color: "#526b80",
            metalness: 0.82,
            roughness: 0.28
        });

        const floorMaterial = new THREE.MeshStandardMaterial({
            color: "#0b1420",
            metalness: 0.55,
            roughness: 0.65
        });

        function addBox(parent, size, position, material) {
            const mesh = new THREE.Mesh(
                new THREE.BoxGeometry(...size),
                material
            );
            mesh.position.set(...position);
            parent.add(mesh);
            return mesh;
        }

        // Floor
        addBox(scene, [34, 0.25, 26], [0, -0.16, -2], floorMaterial);

        const grid = new THREE.GridHelper(
            34, 42, 0x246a78, 0x183344
        );
        grid.position.set(0, 0.01, -2);
        grid.material.transparent = true;
        grid.material.opacity = 0.3;
        scene.add(grid);

        // Back wall
        const wallMaterial = new THREE.MeshStandardMaterial({
            color: "#101c2a",
            metalness: 0.3,
            roughness: 0.85
        });

        addBox(scene, [34, 12, 0.35], [0, 5.8, -9], wallMaterial);

        // Live rack registry
        const rackGroups = [];
        const animatedLights = [];

        const LOAD_COLORS = {
            idle: new THREE.Color("#17383e"),
            low: new THREE.Color("#43e8e1"),
            moderate: new THREE.Color("#4e8fff"),
            high: new THREE.Color("#ffb547"),
            critical: new THREE.Color("#ff526b")
        };

        function getLoadColor(load) {
            if (load >= 90) return LOAD_COLORS.critical;
            if (load >= 70) return LOAD_COLORS.high;
            if (load >= 40) return LOAD_COLORS.moderate;
            if (load > 0) return LOAD_COLORS.low;
            return LOAD_COLORS.idle;
        }

        function createRack(x, z, serverIndex, scale = 1) {
            const rack = new THREE.Group();
            rack.position.set(x, 0, z);
            rack.scale.setScalar(scale);
            scene.add(rack);

            // Cabinet body
            addBox(
                rack, [1.55, 5.1, 1.15],
                [0, 2.65, 0], shellMaterial
            );

            addBox(
                rack, [1.38, 4.82, 0.08],
                [0, 2.65, 0.59], innerMaterial
            );

            // Cabinet rails
            for (const railX of [-0.66, 0.66]) {
                addBox(
                    rack, [0.055, 4.9, 0.12],
                    [railX, 2.65, 0.65], metalMaterial
                );
            }

            // Top and bottom trim
            addBox(
                rack, [1.55, 0.12, 1.18],
                [0, 5.22, 0], metalMaterial
            );

            addBox(
                rack, [1.55, 0.12, 1.18],
                [0, 0.08, 0], metalMaterial
            );

            // Individual server blades
            const rackLights = [];

            for (let i = 0; i < 8; i++) {
                const y = 0.62 + i * 0.56;

                addBox(
                    rack, [1.23, 0.43, 0.16],
                    [0, y, 0.69],
                    i % 3 === 0 ? metalMaterial : innerMaterial
                );

                // Ventilation slots
                for (let v = 0; v < 4; v++) {
                    addBox(
                        rack, [0.035, 0.23, 0.025],
                        [-0.38 + v * 0.1, y, 0.79],
                        metalMaterial
                    );
                }

                // Individually controlled LED material
                const ledMaterial = new THREE.MeshStandardMaterial({
                    color: LOAD_COLORS.idle,
                    emissive: LOAD_COLORS.idle,
                    emissiveIntensity: 1.0
                });

                const led = new THREE.Mesh(
                    new THREE.SphereGeometry(0.035, 10, 10),
                    ledMaterial
                );

                led.position.set(0.43, y, 0.79);
                rack.add(led);

                const lightRecord = {
                    mesh: led,
                    material: ledMaterial,
                    offset: Math.random() * Math.PI * 2,
                    speed: 1.2 + Math.random() * 2
                };

                rackLights.push(lightRecord);
                animatedLights.push(lightRecord);
            }

            // Side panel
            addBox(
                rack, [0.08, 4.7, 0.7],
                [-0.79, 2.65, 0], shellMaterial
            );

            // Rack identification panel
            const panelMaterial = new THREE.MeshStandardMaterial({
                color: "#102b39",
                emissive: "#123e50",
                emissiveIntensity: 0.8
            });

            const statusPanel = addBox(
                rack, [0.16, 0.12, 0.035],
                [0, 5.05, 0.62], panelMaterial
            );

            const rackRecord = {
                serverIndex,
                group: rack,
                lights: rackLights,
                panelMaterial,
                statusPanel,
                cpu: 0,
                ram: 0,
                activeTasks: 0
            };

            rackGroups.push(rackRecord);
            return rackRecord;
        }

        // Exactly 10 racks: one visual rack per simulated server.
        const rackPositions = [
            [-5.2, -1.5],
            [-2.6, -1.5],
            [0, -1.5],
            [2.6, -1.5],
            [5.2, -1.5],
            [-5.2, -6.2],
            [-2.6, -6.2],
            [0, -6.2],
            [2.6, -6.2],
            [5.2, -6.2]
        ];

        rackPositions.forEach(([x, z], index) => {
            createRack(x, z, index, z < -5 ? 0.92 : 1);
        });

        // Apply actual simulation telemetry to rack visuals.
        function updateRackTelemetry(detail) {
            if (!detail || !Array.isArray(detail.servers)) return;

            const servers = detail.servers;

            rackGroups.forEach((rack) => {
                const server = servers[rack.serverIndex];

                if (!server) {
                    rack.cpu = 0;
                    rack.ram = 0;
                    rack.activeTasks = 0;
                    return;
                }

                rack.cpu = Number(server.cpu_utilization_percent) || 0;
                rack.ram = Number(server.ram_utilization_percent) || 0;
                rack.activeTasks = Number(server.active_tasks) || 0;

                // Display the higher of CPU and RAM as rack load.
                const load = Math.max(rack.cpu, rack.ram);
                const color = getLoadColor(load);

                rack.lights.forEach(({ material }) => {
                    material.color.copy(color);
                    material.emissive.copy(color);
                });

                rack.panelMaterial.color.copy(color);
                rack.panelMaterial.emissive.copy(color);
                rack.panelMaterial.emissiveIntensity =
                    load >= 90 ? 2.8 :
                    load >= 70 ? 2.2 :
                    load > 0 ? 1.5 : 0.35;

                rack.statusPanel.scale.x = 0.5 + (load / 100);
            });

            // Keep latest simulation status available for scene behavior.
            simulationState.status = detail.status || "idle";
            simulationState.time = Number(detail.simulation_time) || 0;
        }

        const simulationState = {
            status: "idle",
            time: 0
        };

        window.addEventListener(
            "ecotwin:telemetry",
            (event) => updateRackTelemetry(event.detail)
        );

        // Ceiling light strips
        for (let i = -2; i <= 2; i++) {
            const strip = new THREE.Mesh(
                new THREE.BoxGeometry(2.5, 0.035, 0.07),
                new THREE.MeshBasicMaterial({
                    color: 0x48dce5,
                    transparent: true,
                    opacity: 0.65
                })
            );

            strip.position.set(i * 3.1, 9, -2);
            scene.add(strip);
        }

        // Atmospheric particles
        const particleCount = 350;
        const particlePositions = new Float32Array(particleCount * 3);

        for (let i = 0; i < particleCount; i++) {
            particlePositions[i * 3] = (Math.random() - 0.5) * 28;
            particlePositions[i * 3 + 1] = Math.random() * 9;
            particlePositions[i * 3 + 2] = -11 + Math.random() * 17;
        }

        const particleGeometry = new THREE.BufferGeometry();
        particleGeometry.setAttribute(
            "position",
            new THREE.BufferAttribute(particlePositions, 3)
        );

        const particleMaterial = new THREE.PointsMaterial({
            color: "#72dce7",
            size: 0.035,
            transparent: true,
            opacity: 0.58,
            sizeAttenuation: true
        });

        const particles = new THREE.Points(
            particleGeometry,
            particleMaterial
        );

        scene.add(particles);

        // Interactive camera movement
        let targetX = 9;
        let targetY = 7;
        let targetLookX = 0;

        const pointer = { x: 0, y: 0 };

        container.addEventListener("pointermove", (event) => {
            const rect = container.getBoundingClientRect();

            pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
            pointer.y = ((event.clientY - rect.top) / rect.height) * 2 - 1;
        });

        container.addEventListener("pointerleave", () => {
            pointer.x = 0;
            pointer.y = 0;
        });

        const clock = new THREE.Clock();

        function animate() {
            requestAnimationFrame(animate);

            const elapsed = clock.getElapsedTime();

            targetX = 9 + pointer.x * 0.75;
            targetY = 7 - pointer.y * 0.35;
            targetLookX = pointer.x * 0.45;

            camera.position.x += (targetX - camera.position.x) * 0.025;
            camera.position.y += (targetY - camera.position.y) * 0.025;
            camera.lookAt(targetLookX, 2, -1);

            cyanLight.intensity = 100 + Math.sin(elapsed * 0.8) * 8;
            blueLight.intensity = 105 + Math.sin(elapsed * 0.65) * 12;

            // Subtle LED pulse without overwriting telemetry colors.
            animatedLights.forEach(({ material, offset, speed }) => {
                const pulse =
                    0.75 +
                    (Math.sin(elapsed * speed + offset) + 1) * 0.25;

                material.emissiveIntensity = pulse * 1.8;
            });

            // Scene atmosphere
            particles.rotation.y = Math.sin(elapsed * 0.05) * 0.035;

            renderer.render(scene, camera);
        }

        animate();

        // Responsive resizing
        const resizeObserver = new ResizeObserver(() => {
            const width = container.clientWidth;
            const height = container.clientHeight;

            if (!width || !height) return;

            camera.aspect = width / height;
            camera.updateProjectionMatrix();
            renderer.setSize(width, height);
            renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.8));
        });

        resizeObserver.observe(container);

    } catch (error) {
        console.error("EcoTwin 3D initialization failed:", error);

        container.innerHTML = `
            <div style="padding:30px;color:#8ba7ba;font-family:monospace">
                3D rendering is unavailable in this browser.
                Please check WebGL support and internet connectivity.
            </div>
        `;
    }
}

// Mobile navigation
const menuButton = document.getElementById("mobileMenu");
const navLinks = document.querySelector(".nav-links");

menuButton?.addEventListener("click", () => {
    navLinks?.classList.toggle("open");
});

navLinks?.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
        navLinks.classList.remove("open");
    });
});

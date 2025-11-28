// Bird Murmuration Simulation using Boids Algorithm
// Implements three main rules: Separation, Alignment, and Cohesion

class Bird {
    constructor(x, y) {
        this.position = { x, y };
        this.velocity = {
            x: (Math.random() - 0.5) * 4,
            y: (Math.random() - 0.5) * 4
        };
        this.acceleration = { x: 0, y: 0 };
        this.size = 3;
    }

    // Apply the three main boids rules
    flock(birds, params) {
        const perceptionRadius = 50;
        let separation = this.separate(birds, perceptionRadius);
        let alignment = this.align(birds, perceptionRadius);
        let cohesion = this.cohere(birds, perceptionRadius);

        // Apply weights to each force
        separation.x *= params.separation;
        separation.y *= params.separation;
        alignment.x *= params.alignment;
        alignment.y *= params.alignment;
        cohesion.x *= params.cohesion;
        cohesion.y *= params.cohesion;

        // Add forces to acceleration
        this.acceleration.x += separation.x;
        this.acceleration.y += separation.y;
        this.acceleration.x += alignment.x;
        this.acceleration.y += alignment.y;
        this.acceleration.x += cohesion.x;
        this.acceleration.y += cohesion.y;
    }

    // Separation: steer to avoid crowding local flockmates
    separate(birds, perceptionRadius) {
        let steering = { x: 0, y: 0 };
        let total = 0;

        for (let other of birds) {
            let distance = this.distance(other);

            if (other !== this && distance < perceptionRadius && distance > 0) {
                let diff = {
                    x: this.position.x - other.position.x,
                    y: this.position.y - other.position.y
                };
                diff.x /= distance * distance; // Weight by distance
                diff.y /= distance * distance;
                steering.x += diff.x;
                steering.y += diff.y;
                total++;
            }
        }

        if (total > 0) {
            steering.x /= total;
            steering.y /= total;
        }

        return steering;
    }

    // Alignment: steer towards the average heading of local flockmates
    align(birds, perceptionRadius) {
        let steering = { x: 0, y: 0 };
        let total = 0;

        for (let other of birds) {
            let distance = this.distance(other);

            if (other !== this && distance < perceptionRadius) {
                steering.x += other.velocity.x;
                steering.y += other.velocity.y;
                total++;
            }
        }

        if (total > 0) {
            steering.x /= total;
            steering.y /= total;

            // Normalize and scale
            const mag = Math.sqrt(steering.x * steering.x + steering.y * steering.y);
            if (mag > 0) {
                steering.x = (steering.x / mag) * 0.1;
                steering.y = (steering.y / mag) * 0.1;
            }
        }

        return steering;
    }

    // Cohesion: steer to move toward the average position of local flockmates
    cohere(birds, perceptionRadius) {
        let steering = { x: 0, y: 0 };
        let total = 0;

        for (let other of birds) {
            let distance = this.distance(other);

            if (other !== this && distance < perceptionRadius) {
                steering.x += other.position.x;
                steering.y += other.position.y;
                total++;
            }
        }

        if (total > 0) {
            steering.x /= total;
            steering.y /= total;
            steering.x -= this.position.x;
            steering.y -= this.position.y;

            // Normalize and scale
            const mag = Math.sqrt(steering.x * steering.x + steering.y * steering.y);
            if (mag > 0) {
                steering.x = (steering.x / mag) * 0.05;
                steering.y = (steering.y / mag) * 0.05;
            }
        }

        return steering;
    }

    // Calculate distance to another bird
    distance(other) {
        const dx = this.position.x - other.position.x;
        const dy = this.position.y - other.position.y;
        return Math.sqrt(dx * dx + dy * dy);
    }

    // Update bird position and velocity
    update(params, width, height) {
        // Update velocity
        this.velocity.x += this.acceleration.x;
        this.velocity.y += this.acceleration.y;

        // Limit speed
        const speed = Math.sqrt(this.velocity.x * this.velocity.x + this.velocity.y * this.velocity.y);
        if (speed > params.maxSpeed) {
            this.velocity.x = (this.velocity.x / speed) * params.maxSpeed;
            this.velocity.y = (this.velocity.y / speed) * params.maxSpeed;
        }

        // Update position
        this.position.x += this.velocity.x;
        this.position.y += this.velocity.y;

        // Reset acceleration
        this.acceleration.x = 0;
        this.acceleration.y = 0;

        // Wrap around edges
        this.edges(width, height);
    }

    // Handle screen edges (wrap around)
    edges(width, height) {
        if (this.position.x > width) this.position.x = 0;
        else if (this.position.x < 0) this.position.x = width;

        if (this.position.y > height) this.position.y = 0;
        else if (this.position.y < 0) this.position.y = height;
    }

    // Draw the bird
    draw(ctx) {
        const angle = Math.atan2(this.velocity.y, this.velocity.x);

        ctx.save();
        ctx.translate(this.position.x, this.position.y);
        ctx.rotate(angle);

        // Draw bird shape (simple triangle)
        ctx.fillStyle = '#000000';
        ctx.beginPath();
        ctx.moveTo(this.size * 2, 0);
        ctx.lineTo(-this.size, this.size);
        ctx.lineTo(-this.size, -this.size);
        ctx.closePath();
        ctx.fill();

        ctx.restore();
    }
}

class Simulation {
    constructor() {
        this.canvas = document.getElementById('canvas');
        this.ctx = this.canvas.getContext('2d');
        this.birds = [];
        this.params = {
            birdCount: 500,
            maxSpeed: 4,
            separation: 1.5,
            alignment: 1.0,
            cohesion: 1.0
        };

        // FPS tracking
        this.lastFrameTime = performance.now();
        this.frameCount = 0;
        this.fps = 0;

        this.resizeCanvas();
        this.initializeBirds();
        this.setupControls();
        this.animate();

        window.addEventListener('resize', () => this.resizeCanvas());
    }

    resizeCanvas() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    initializeBirds() {
        this.birds = [];
        for (let i = 0; i < this.params.birdCount; i++) {
            const x = Math.random() * this.canvas.width;
            const y = Math.random() * this.canvas.height;
            this.birds.push(new Bird(x, y));
        }
        this.updateStats();
    }

    setupControls() {
        // Bird count
        const birdCountSlider = document.getElementById('birdCount');
        const birdCountValue = document.getElementById('birdCountValue');
        birdCountSlider.addEventListener('input', (e) => {
            this.params.birdCount = parseInt(e.target.value);
            birdCountValue.textContent = e.target.value;
            this.initializeBirds();
        });

        // Max speed
        const maxSpeedSlider = document.getElementById('maxSpeed');
        const maxSpeedValue = document.getElementById('maxSpeedValue');
        maxSpeedSlider.addEventListener('input', (e) => {
            this.params.maxSpeed = parseFloat(e.target.value);
            maxSpeedValue.textContent = e.target.value;
        });

        // Separation
        const separationSlider = document.getElementById('separation');
        const separationValue = document.getElementById('separationValue');
        separationSlider.addEventListener('input', (e) => {
            this.params.separation = parseFloat(e.target.value);
            separationValue.textContent = e.target.value;
        });

        // Alignment
        const alignmentSlider = document.getElementById('alignment');
        const alignmentValue = document.getElementById('alignmentValue');
        alignmentSlider.addEventListener('input', (e) => {
            this.params.alignment = parseFloat(e.target.value);
            alignmentValue.textContent = e.target.value;
        });

        // Cohesion
        const cohesionSlider = document.getElementById('cohesion');
        const cohesionValue = document.getElementById('cohesionValue');
        cohesionSlider.addEventListener('input', (e) => {
            this.params.cohesion = parseFloat(e.target.value);
            cohesionValue.textContent = e.target.value;
        });

        // Reset button
        const resetBtn = document.getElementById('resetBtn');
        resetBtn.addEventListener('click', () => {
            this.initializeBirds();
        });

        // Toggle stats
        const toggleStatsBtn = document.getElementById('toggleStats');
        const statsPanel = document.getElementById('stats');
        toggleStatsBtn.addEventListener('click', () => {
            statsPanel.classList.toggle('hidden');
        });

        // Mouse interaction - birds avoid cursor
        this.canvas.addEventListener('mousemove', (e) => {
            const mouseX = e.clientX;
            const mouseY = e.clientY;

            for (let bird of this.birds) {
                const dx = bird.position.x - mouseX;
                const dy = bird.position.y - mouseY;
                const distance = Math.sqrt(dx * dx + dy * dy);

                if (distance < 100 && distance > 0) {
                    const force = (100 - distance) / 100;
                    bird.acceleration.x += (dx / distance) * force * 2;
                    bird.acceleration.y += (dy / distance) * force * 2;
                }
            }
        });
    }

    updateStats() {
        document.getElementById('statBirds').textContent = this.birds.length;
    }

    updateFPS() {
        this.frameCount++;
        const currentTime = performance.now();
        const elapsed = currentTime - this.lastFrameTime;

        if (elapsed >= 1000) {
            this.fps = Math.round((this.frameCount * 1000) / elapsed);
            document.getElementById('statFPS').textContent = this.fps;
            this.frameCount = 0;
            this.lastFrameTime = currentTime;
        }
    }

    animate() {
        // Clear canvas with slight trail effect for smooth murmuration
        this.ctx.fillStyle = 'rgba(102, 126, 234, 0.1)';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // Update and draw all birds
        for (let bird of this.birds) {
            bird.flock(this.birds, this.params);
            bird.update(this.params, this.canvas.width, this.canvas.height);
            bird.draw(this.ctx);
        }

        this.updateFPS();
        requestAnimationFrame(() => this.animate());
    }
}

// Initialize simulation when page loads
window.addEventListener('DOMContentLoaded', () => {
    new Simulation();
});

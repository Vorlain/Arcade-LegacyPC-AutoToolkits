#pragma once
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <mutex>
#include <thread>
#include <unordered_set>

#if defined(__x86_64__) || defined(_M_X64)
#include <immintrin.h>
#define ARCADE_PAUSE() _mm_pause()
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCADE_PAUSE() __asm__ __volatile__("yield" ::: "memory")
#else
#define ARCADE_PAUSE() std::this_thread::yield()
#endif

struct ArcadeConfig {
    bool free_play = true;
    bool tate_vertical_rotate = false;
    uint16_t ggpo_udp_port = 7000;
};

class ArcadeFramePacer {
    using Clock = std::chrono::high_resolution_clock;
    Clock::time_point last_ = Clock::now();
    double fps_ = 60.0;
public:
    explicit ArcadeFramePacer(double fps = 60.0) : fps_(fps) {}
    void wait_next_frame() {
        auto deadline = last_ + std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(1.0 / fps_));
        if (deadline > Clock::now() + std::chrono::milliseconds(2)) std::this_thread::sleep_until(deadline - std::chrono::milliseconds(2));
        while (Clock::now() < deadline) ARCADE_PAUSE();
        last_ = Clock::now();
    }
};

class ArcadeTraceLogger {
    std::mutex mtx_;
    std::unordered_set<uint64_t> seen_;
    std::ofstream out_;
public:
    explicit ArcadeTraceLogger(const char* path = "arcade_trace_misses.jsonl") : out_(path, std::ios::app) {}
    void log_miss(const char* sys, const char* kind, uint64_t pc, uint64_t op) {
        std::lock_guard<std::mutex> lock(mtx_);
        if (seen_.insert((pc << 16) ^ op).second && out_) {
            char buf[256];
            std::snprintf(buf, sizeof(buf), "{\"system\":\"%s\",\"kind\":\"%s\",\"pc\":\"0x%llX\",\"detail\":\"0x%llX\"}\n",
                          sys, kind, static_cast<unsigned long long>(pc), static_cast<unsigned long long>(op));
            out_ << buf; out_.flush();
        }
    }
};

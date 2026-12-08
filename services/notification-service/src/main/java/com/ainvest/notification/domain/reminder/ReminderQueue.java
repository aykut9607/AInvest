package com.ainvest.notification.domain.reminder;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.PriorityQueue;

/**
 * Min-heap of upcoming reminders for every user, nearest first. Adding and taking the next one is O(log n); looking at
 * the next one is O(1), so the scheduler never scans users who have nothing due.
 * <p>
 * A user's reminders are replaced as a whole every time the user is evaluated (the profile or the reminder days may
 * have changed). Removing them from the middle of a heap would be O(n), so the old ones stay in the heap and are
 * skipped when they reach the top (lazy deletion: every entry carries the generation it was planned in). When the
 * skipped entries outnumber the live ones the heap is rebuilt, so it never grows without bound.
 * <p>
 * Thread-safe: requests (a check after a new spending) and the scheduler thread both use it.
 */
public final class ReminderQueue {

    private static final int COMPACT_SLACK = 64;

    private record Entry(Reminder reminder, long generation) {
    }

    private final PriorityQueue<Entry> heap = new PriorityQueue<>(Comparator.comparing(Entry::reminder, Reminder.ORDER));
    private final Map<String, Long> generations = new HashMap<>();
    private final Map<String, Integer> liveByUser = new HashMap<>();
    private long lastGeneration;
    private int live;

    // the user's whole plan from now on; earlier entries of the user are dropped
    public synchronized void replace(String userId, Collection<Reminder> reminders) {
        long generation = ++lastGeneration;
        generations.put(userId, generation);
        for (Reminder reminder : reminders) {
            if (!userId.equals(reminder.userId())) {
                throw new IllegalArgumentException("Reminder belongs to another user");
            }
            heap.add(new Entry(reminder, generation));
        }
        setLive(userId, reminders.size());
        compactIfMostlyStale();
    }

    // one more reminder in the user's current plan (a retry after Finance was down)
    public synchronized void add(Reminder reminder) {
        long generation = generations.computeIfAbsent(reminder.userId(), u -> ++lastGeneration);
        heap.add(new Entry(reminder, generation));
        setLive(reminder.userId(), liveByUser.getOrDefault(reminder.userId(), 0) + 1);
    }

    public synchronized void remove(String userId) {
        replace(userId, List.of());
    }

    // every reminder whose moment has come, earliest first
    public synchronized List<Reminder> pollDue(Instant now) {
        List<Reminder> due = new ArrayList<>();
        while (!heap.isEmpty() && !heap.peek().reminder().fireAt().isAfter(now)) {
            Entry entry = heap.poll();
            if (isLive(entry)) {
                due.add(entry.reminder());
                setLive(entry.reminder().userId(), liveByUser.get(entry.reminder().userId()) - 1);
            }
        }
        return due;
    }

    public synchronized Optional<Reminder> peek() {
        while (!heap.isEmpty() && !isLive(heap.peek())) {
            heap.poll();
        }
        return heap.isEmpty() ? Optional.empty() : Optional.of(heap.peek().reminder());
    }

    // the user's live reminders, earliest first (for the tests and for looking into a running service)
    public synchronized List<Reminder> planned(String userId) {
        return heap.stream().filter(e -> e.reminder().userId().equals(userId) && isLive(e))
                .map(Entry::reminder).sorted(Reminder.ORDER).toList();
    }

    // live reminders (planned and not fired yet)
    public synchronized int size() {
        return live;
    }

    // entries physically in the heap, stale ones included (for the tests and the log)
    synchronized int heapSize() {
        return heap.size();
    }

    private boolean isLive(Entry entry) {
        Long current = generations.get(entry.reminder().userId());
        return current != null && current == entry.generation();
    }

    private void setLive(String userId, int count) {
        live += count - liveByUser.getOrDefault(userId, 0);
        if (count == 0) {
            liveByUser.remove(userId);
        } else {
            liveByUser.put(userId, count);
        }
    }

    private void compactIfMostlyStale() {
        if (heap.size() <= 2 * live + COMPACT_SLACK) {
            return;
        }
        List<Entry> keep = heap.stream().filter(this::isLive).toList();
        heap.clear();
        heap.addAll(keep);
        // users with nothing planned no longer need a generation
        generations.keySet().retainAll(liveByUser.keySet());
    }
}

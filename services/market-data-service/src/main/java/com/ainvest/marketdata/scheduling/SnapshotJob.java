package com.ainvest.marketdata.scheduling;

import com.ainvest.marketdata.domain.service.SnapshotService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

// wakes up every retry-delay (5 min) and fetches the pairs that are due (SnapshotService: hourly after a success,
// 5 min after a failure). fixedDelay: the next round starts after the previous one ended, so a slow provider
// (retries, timeouts) never makes two rounds overlap. The first round runs shortly after start
@Component
@ConditionalOnProperty(prefix = "market-data.snapshots", name = "enabled", havingValue = "true")
public class SnapshotJob {

    private static final Logger log = LoggerFactory.getLogger(SnapshotJob.class);

    private final SnapshotService snapshotService;

    public SnapshotJob(SnapshotService snapshotService) {
        this.snapshotService = snapshotService;
    }

    @Scheduled(initialDelayString = "${market-data.snapshots.initial-delay:PT10S}",
            fixedDelayString = "${market-data.snapshots.retry-delay:PT5M}")
    public void run() {
        SnapshotService.Summary summary = snapshotService.collect();
        if (summary.fetched() + summary.failed() == 0) {
            return; // nothing was due
        }
        log.info("FX snapshots: {} fetched, {} saved, {} unchanged, {} failed",
                summary.fetched(), summary.saved(), summary.unchanged(), summary.failed());
    }
}

package com.ainvest.marketdata.scheduling;

import com.ainvest.marketdata.domain.service.SnapshotService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

// the hourly fetch. fixedDelay: the next round starts an hour after the previous one ended, so a slow provider
// (retries, timeouts) never makes two rounds overlap. The first round runs shortly after start, so a fresh
// service has rates within seconds instead of an hour
@Component
@ConditionalOnProperty(prefix = "market-data.snapshots", name = "enabled", havingValue = "true")
public class SnapshotJob {

    private static final Logger log = LoggerFactory.getLogger(SnapshotJob.class);

    private final SnapshotService snapshotService;

    public SnapshotJob(SnapshotService snapshotService) {
        this.snapshotService = snapshotService;
    }

    @Scheduled(initialDelayString = "${market-data.snapshots.initial-delay:PT10S}",
            fixedDelayString = "${market-data.snapshots.interval:PT1H}")
    public void run() {
        SnapshotService.Summary summary = snapshotService.collect();
        log.info("FX snapshots: {} fetched, {} saved, {} unchanged, {} failed",
                summary.fetched(), summary.saved(), summary.unchanged(), summary.failed());
    }
}

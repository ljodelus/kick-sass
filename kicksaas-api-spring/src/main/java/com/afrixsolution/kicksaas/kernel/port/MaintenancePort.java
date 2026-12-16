// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.port;

/**
 * Maintenance state of the instance. Implemented by the platform module; used by the request guard
 * and the job queue.
 */
public interface MaintenancePort {

  /** Returns the current maintenance state of the instance. */
  MaintenanceState current();

  /** Maintenance state of the instance. */
  enum MaintenanceState {
    /** No maintenance. */
    NONE,
    /** Maintenance in read-only mode: writes are refused. */
    READ_ONLY,
    /** Announced unavailability: every request is refused, except the console. */
    UNAVAILABLE
  }
}

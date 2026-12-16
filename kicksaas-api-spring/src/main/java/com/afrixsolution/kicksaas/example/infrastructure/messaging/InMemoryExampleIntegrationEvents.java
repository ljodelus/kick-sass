// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.infrastructure.messaging;

import com.afrixsolution.kicksaas.example.application.port.ExampleIntegrationEvents;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteEvent;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Keeps the published events in memory: the reference module has no event in the contract. A real
 * module translates each domain event into its generated integration type and writes it to the
 * outbox here.
 */
public final class InMemoryExampleIntegrationEvents implements ExampleIntegrationEvents {

  private final List<NoteEvent> published = new CopyOnWriteArrayList<>();

  @Override
  public void publish(List<NoteEvent> events) {
    published.addAll(events);
  }

  /** Returns the events published so far, oldest first. */
  public List<NoteEvent> published() {
    return List.copyOf(published);
  }
}

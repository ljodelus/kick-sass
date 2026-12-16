// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.application.port;

import com.afrixsolution.kicksaas.example.domain.model.note.NoteEvent;
import java.util.List;

/**
 * Publishes the domain events of the example module to the other modules. It receives domain events
 * only: no generated type reaches the application layer.
 */
public interface ExampleIntegrationEvents {

  /**
   * Publishes events, in the order given.
   *
   * @param events the events pulled from an aggregate
   */
  void publish(List<NoteEvent> events);
}

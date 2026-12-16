// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.infrastructure.config;

import com.afrixsolution.kicksaas.example.api.ExampleApi;
import com.afrixsolution.kicksaas.example.application.command.note.CreateNote;
import com.afrixsolution.kicksaas.example.application.command.note.CreateNoteHandler;
import com.afrixsolution.kicksaas.example.application.port.ExampleIntegrationEvents;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteRepository;
import com.afrixsolution.kicksaas.example.infrastructure.messaging.InMemoryExampleIntegrationEvents;
import com.afrixsolution.kicksaas.example.infrastructure.persistence.InMemoryNoteRepository;
import com.afrixsolution.kicksaas.example.interfaces.module.ExampleModuleApi;
import com.afrixsolution.kicksaas.kernel.types.IdGenerator;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Wiring of the example module. The composition root imports it: adding a module means one import
 * there, without changing the core.
 */
@Configuration(proxyBeanMethods = false)
public class ExampleConfiguration {

  @Bean
  NoteRepository noteRepository() {
    return new InMemoryNoteRepository();
  }

  @Bean
  ExampleIntegrationEvents exampleIntegrationEvents() {
    return new InMemoryExampleIntegrationEvents();
  }

  @Bean
  CreateNote createNote(
      NoteRepository notes, ExampleIntegrationEvents integrationEvents, IdGenerator ids) {
    return new CreateNoteHandler(notes, integrationEvents, ids);
  }

  @Bean
  ExampleApi exampleApi(CreateNote createNote) {
    return new ExampleModuleApi(createNote);
  }
}

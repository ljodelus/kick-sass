// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import com.afrixsolution.kicksaas.kernel.types.DomainEvent;

/** Events of the Note aggregate. */
public sealed interface NoteEvent extends DomainEvent permits NoteCreated {}
